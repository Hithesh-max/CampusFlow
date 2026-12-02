import json,datetime,mimetypes
from decimal import Decimal
from functools import wraps
from django.http import JsonResponse,FileResponse,HttpResponse
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.models import User
from django.views.decorators.csrf import ensure_csrf_cookie
from django.db import transaction,IntegrityError
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.conf import settings
from .models import *
REG={'classes':Classroom,'students':Student,'lessons':Lesson,'attendance':Attendance,'materials':Material,'assignments':Assignment,'submissions':Submission,'quizzes':Quiz,'attempts':Attempt,'exams':Exam,'marks':Mark,'notices':Notice,'charges':Charge,'payments':Payment,'buses':Bus,'trips':Trip,'beds':Bed,'leaves':Leave,'complaints':Complaint,'audit':Audit}
EDIT={'admin':set(REG)-{'audit','attendance','attempts'},'teacher':{'materials','assignments','quizzes','exams','notices'},'student':{'leaves','complaints'},'parent':{'leaves'},'driver':set()}
def data(r): return json.loads(r.body or '{}') if r.content_type=='application/json' else r.POST.dict()
def js(obj):
 d={f.name if not f.is_relation else f.name+'_id':getattr(obj,f.attname) for f in obj._meta.fields if f.name!='school'}
 for k,v in list(d.items()):
  if hasattr(v,'name') and hasattr(v,'storage'): d[k]=f'/api/files/{obj._meta.model_name}/{obj.pk}' if v.name else ''
 if isinstance(obj,Bus):d['students']=list(obj.students.values_list('id',flat=True))
 return d
class Problem(Exception):
 def __init__(self,msg,status=400):self.msg,self.status=msg,status

def api(fn):
 @wraps(fn)
 def wrapped(r,*a,**kw):
  try:
   if not r.user.is_authenticated:raise Problem('Please sign in.',401)
   r.member=Membership.objects.select_related('school','student','classroom').get(pk=r.session.get('membership'),user=r.user)
   return fn(r,*a,**kw)
  except Problem as e:return JsonResponse({'error':e.msg},status=e.status)
  except (Membership.DoesNotExist,KeyError,ValueError,TypeError,ValidationError) as e:return JsonResponse({'error':'Invalid or incomplete request. '+str(e)[:180]},status=400)
  except IntegrityError:return JsonResponse({'error':'This conflicts with an existing record. Please check the details.'},status=409)
  except (Student.DoesNotExist,Classroom.DoesNotExist):return JsonResponse({'error':'Record not found.'},status=404)
 return wrapped

def scope(m,key):
 q=REG[key].objects.filter(school=m.school)
 if m.role=='admin':return q
 if key=='audit':return q.none()
 if key=='notices':
  cl=m.student.classroom if m.role in ['student','parent'] and m.student else m.classroom
  return q.filter(models.Q(audience='School')|models.Q(audience=cl.name if cl else ''))
 if m.role=='teacher':
  if key in ['classes']:return q.filter(id=m.classroom_id)
  if key in ['students','lessons','materials','assignments','quizzes','exams']:return q.filter(classroom=m.classroom)
  if key in ['attendance','submissions','marks']:return q.filter(student__classroom=m.classroom)
  return q.none()
 if m.role in ['student','parent']:
  sid=m.student_id; cid=m.student.classroom_id if m.student else None
  if key=='students':return q.filter(id=sid)
  if key=='classes':return q.filter(id=cid)
  if key in ['lessons','materials','assignments','quizzes']:return q.filter(classroom_id=cid)
  if key=='exams':return q.filter(classroom_id=cid,status='Published')
  if key=='marks':return q.filter(student_id=sid,exam__status='Published')
  if key in ['attendance','submissions','attempts','charges','payments','beds','leaves','complaints']:return q.filter(student_id=sid)
  if key=='buses':return q.filter(students__id=sid)
  if key=='trips':return q.filter(bus__students__id=sid)
  return q.none()
 if m.role=='driver':
  if key=='buses':return q.filter(driver=m.display_name)
  if key=='trips':return q.filter(bus__driver=m.display_name)
  return q.none()
 return q.none()
def getobj(m,key,pk):
 obj=scope(m,key).filter(pk=pk).first()
 if not obj:raise Problem('Record not found or access denied.',404)
 return obj

def log(m,action):Audit.objects.create(school=m.school,actor=m.display_name,action=action)
@ensure_csrf_cookie
def public(r):return JsonResponse({'schools':list(School.objects.values('id','name','code','city','year'))})
@ensure_csrf_cookie
def auth(r):
 if r.method!='POST':return JsonResponse({'error':'POST required'},status=405)
 d=data(r)
 if d.get('action')=='logout':logout(r);return JsonResponse({'ok':True})
 u=authenticate(r,username=d.get('username',''),password=d.get('password',''))
 m=Membership.objects.filter(user=u,school__code=d.get('school'),role=d.get('role')).first() if u else None
 if not m:return JsonResponse({'error':'Check your school, role, username and password.'},status=401)
 login(r,u);r.session['membership']=m.pk;return JsonResponse({'ok':True})
def register(r):
 if r.method!='POST':return JsonResponse({'error':'POST required'},status=405)
 try:
  d=data(r)
  if len(d.get('password',''))<10:raise ValueError('Use a password of at least 10 characters.')
  if not all(d.get(k) for k in ['name','code','username','admin']):raise ValueError('Complete the school and admin details.')
  with transaction.atomic():
   s=School.objects.create(name=d['name'],code=d['code'].lower(),city=d.get('city',''))
   u=User.objects.create_user(d['username'],password=d['password'])
   m=Membership.objects.create(school=s,user=u,role='admin',display_name=d['admin'])
  login(r,u);r.session['membership']=m.pk
  return JsonResponse({'ok':True})
 except (ValueError,IntegrityError) as e:return JsonResponse({'error':'School code or username already exists.' if isinstance(e,IntegrityError) else str(e)},status=400)
@api
def state(r):
 m=r.member; out={'school':js(m.school),'user':{'name':m.display_name,'role':m.role,'student':m.student_id,'classroom':m.classroom_id},'today':timezone.localdate().isoformat()}
 for key in REG:
  out[key]=[js(o) for o in scope(m,key).order_by('id')]
  if key=='quizzes' and m.role in ['student','parent']:
   for quiz in out[key]:quiz['questions']=[{k:v for k,v in q.items() if k!='answer'} for q in quiz['questions']]
 return JsonResponse(out)

def validate(m,obj,d):
 if isinstance(obj,Notice) and m.role=='teacher' and d.get('audience',obj.audience)!=(m.classroom.name if m.classroom else None):raise Problem('Teachers can post only to their assigned class.',403)
 for field in ['maximum','minutes','capacity']:
  if field in d and int(d[field])<1:raise Problem(field.title()+' must be greater than zero.')
 for f in obj._meta.fields:
  if f.is_relation and f.name!='school' and f.attname in d:
   target=f.related_model.objects.filter(pk=d[f.attname],school=m.school).first() if d[f.attname] else None
   if d[f.attname] and not target:raise Problem('Related record is not in this school.')
   if m.role=='teacher' and f.name=='classroom' and d[f.attname]!=m.classroom_id:raise Problem('Class not assigned.',403)
 if isinstance(obj,(Charge,Payment)) and Decimal(str(d.get('amount',getattr(obj,'amount',0))))<=0:raise Problem('Amount must be greater than zero.')
 if isinstance(obj,Lesson):
  if d.get('start','')>=d.get('end','zz'):raise Problem('End time must be after start.')
  q=Lesson.objects.filter(school=m.school,weekday=d.get('weekday'),start__lt=d.get('end'),end__gt=d.get('start')).exclude(pk=obj.pk)
  if q.filter(models.Q(classroom_id=d.get('classroom_id'))|models.Q(teacher=d.get('teacher'))).exists():raise Problem('Teacher or class has an overlapping period.',409)
 if isinstance(obj,Leave) and d.get('end','')<d.get('start',''):raise Problem('Return date must follow departure.')
 if isinstance(obj,Quiz):
  qs=d.get('questions',obj.questions)
  if not qs or any(not q.get('text') or len(q.get('options',[]))<2 or int(q.get('answer',-1)) not in range(len(q['options'])) for q in qs):raise Problem('Each question needs text, choices and a correct answer.')
 if isinstance(obj,Exam) and obj.pk and obj.status!='Draft':raise Problem('Submitted or published exam cannot be edited.')
@api
def resource(r,key,pk=None):
 if key not in REG:return JsonResponse({'error':'Unknown module'},status=404)
 m=r.member
 if r.method not in ['POST','PATCH','DELETE']:raise Problem('Unsupported action.',405)
 if key not in EDIT.get(m.role,set()):raise Problem('You cannot perform this action.',403)
 obj=getobj(m,key,pk) if pk else REG[key](school=m.school)
 if pk and key in ['payments','charges']:raise Problem('Posted financial records cannot be edited. Adjustment workflow is a future phase.')
 if r.method=='DELETE':raise Problem('Archival is not implemented in this build; records are retained.')
 d=data(r)
 for f in obj._meta.fields:
  if f.is_relation and f.attname in d:d[f.attname]=int(d[f.attname]) if d[f.attname] else None
 allowed={f.attname for f in obj._meta.fields if f.name not in ['id','school','created_at']}
 if m.role in ['student','parent']:d['student_id']=m.student_id;d['status']='Pending' if key=='leaves' else 'Open'
 if key=='submissions':raise Problem('Use submit/grade workflow.')
 if key=='exams':d.pop('status',None)
 validate(m,obj,d)
 for k,v in d.items():
  if k in allowed and k!='file':setattr(obj,k,v if v!='' else None if obj._meta.get_field(k.removesuffix('_id')).null else '')
 if 'file' in r.FILES:
  f=r.FILES['file']
  if f.size>20*1024*1024:raise Problem('File must be under 20 MB.')
  if f.name.lower().split('.')[-1] not in ['pdf','txt','png','jpg','jpeg','docx','xlsx','pptx']:raise Problem('File type not supported.')
  obj.file=f
 obj.full_clean();obj.save()
 if key=='buses' and isinstance(d.get('students'),list):obj.students.set(Student.objects.filter(school=m.school,id__in=d['students']))
 log(m,f'{"Updated" if pk else "Created"} {key}: {getattr(obj,"title",getattr(obj,"name",obj.pk))}')
 return JsonResponse({'ok':True,'record':js(obj)})
@api
def action(r,key,pk,command):
 if r.method!='POST':raise Problem('POST required.',405)
 m=r.member;obj=getobj(m,key,pk);d=data(r)
 with transaction.atomic():
  if key=='lessons' and command=='attendance':
   if m.role not in ['teacher','admin']:raise Problem('Not allowed.',403)
   rows=d['rows']; valid=list(Student.objects.filter(classroom=obj.classroom,status='Active').values_list('id',flat=True))
   if set(map(int,rows))!=set(valid) or any(v not in ['Present','Absent','Late','Leave'] for v in rows.values()):raise Problem('Mark every eligible student before submitting.')
   for sid,v in rows.items():Attendance.objects.update_or_create(school=m.school,lesson=obj,student_id=sid,date=d['date'],defaults={'status':v})
  elif key=='assignments' and command=='submit':
   if m.role!='student':raise Problem('Students submit their own work.',403)
   sub,_=Submission.objects.get_or_create(school=m.school,assignment=obj,student=m.student)
   sub.text=d.get('text','');sub.status='Late' if timezone.now()>obj.due else 'Submitted'
   if 'file' in r.FILES:
    f=r.FILES['file']
    if f.size>20*1024*1024 or f.name.lower().split('.')[-1] not in ['pdf','txt','png','jpg','jpeg','docx','xlsx','pptx']:raise Problem('Unsupported file or size exceeds 20 MB.')
    sub.file=f
   if not sub.text and not sub.file:raise Problem('Add an answer or attach a file.')
   sub.score=None;sub.feedback='';sub.save()
  elif key=='submissions' and command=='grade':
   if m.role not in ['teacher','admin']:raise Problem('Not allowed.',403)
   score=Decimal(str(d['score']))
   if not 0<=score<=obj.assignment.maximum:raise Problem('Score outside the assignment maximum.')
   obj.score=score;obj.feedback=d.get('feedback','');obj.status='Graded';obj.save()
  elif key=='quizzes' and command in ['start','answer','finish']:
   if m.role!='student':raise Problem('Student access required.',403)
   attempt,_=Attempt.objects.get_or_create(school=m.school,quiz=obj,student=m.student)
   expired=timezone.now()>=attempt.started+datetime.timedelta(minutes=obj.minutes)
   if attempt.status!='Completed':
    if not expired and command!='start':attempt.answers=d.get('answers',{})
    if expired or command=='finish':
     attempt.score=sum(str(attempt.answers.get(str(i),''))==str(q['answer']) for i,q in enumerate(obj.questions));attempt.status='Completed'
    attempt.save()
   return JsonResponse({'ok':True,'attempt':js(attempt),'expires':(attempt.started+datetime.timedelta(minutes=obj.minutes)).isoformat()})
  elif key=='exams':
   if m.role not in ['teacher','admin']:raise Problem('Not allowed.',403)
   if command=='marks':
    if obj.status!='Draft':raise Problem('Only draft marks can be edited.')
    for sid,score in d['marks'].items():
     if not Student.objects.filter(pk=sid,school=m.school,classroom=obj.classroom).exists():raise Problem('Student not in this class.')
     n=Decimal(str(score))
     if not 0<=n<=obj.maximum:raise Problem('Marks must be between zero and maximum.')
     Mark.objects.update_or_create(school=m.school,exam=obj,student_id=sid,defaults={'score':n})
   elif command in ['submit','approve','publish','return']:
    transitions={'submit':('Draft','Submitted'),'approve':('Submitted','Approved'),'publish':('Approved','Published'),'return':('Submitted','Draft')}
    before,after=transitions[command]
    if command!='submit' and m.role!='admin':raise Problem('Admin review required.',403)
    if obj.status!=before:raise Problem('This transition is not available.')
    if command=='submit' and obj.mark_set.count()!=Student.objects.filter(classroom=obj.classroom,status='Active').count():raise Problem('Enter marks for all active students first.')
    obj.status=after;obj.save()
   else:raise Problem('Unknown exam action.')
  elif key=='buses' and command=='start':
   if m.role not in ['driver','admin']:raise Problem('Driver access required.',403)
   if Trip.objects.filter(bus=obj,status='Active').exists():raise Problem('Trip already active.')
   Trip.objects.create(school=m.school,bus=obj)
  elif key=='trips' and command in ['location','end']:
   if m.role not in ['driver','admin'] or obj.status!='Active':raise Problem('Active assigned trip required.',403)
   if command=='end':obj.status='Ended'
   else:
    lat,lon=float(d['latitude']),float(d['longitude'])
    if not -90<=lat<=90 or not -180<=lon<=180:raise Problem('Invalid coordinates.')
    obj.latitude, obj.longitude, obj.accuracy,obj.updated=lat,lon,max(0,float(d.get('accuracy',0))),timezone.now()
   obj.save()
  elif key=='beds' and command in ['allocate','release']:
   if m.role!='admin':raise Problem('Admin access required.',403)
   obj=Bed.objects.select_for_update().get(pk=obj.pk)
   if command=='allocate':
    if obj.student_id:raise Problem('Bed is occupied.')
    obj.student=Student.objects.get(pk=d['student_id'],school=m.school)
   else:obj.student=None
   obj.save()
  elif key=='leaves' and command in ['approve','reject','checkout','checkin']:
   if m.role!='admin':raise Problem('Admin access required.',403)
   rules={'approve':('Pending','Approved'),'reject':('Pending','Rejected'),'checkout':('Approved','Away'),'checkin':('Away','Returned')}
   before,after=rules[command]
   if obj.status!=before:raise Problem('Invalid leave transition.')
   obj.status=after;obj.save()
  elif key=='complaints' and command=='resolve':
   if m.role!='admin':raise Problem('Admin access required.',403)
   obj.status='Resolved';obj.save()
  else:raise Problem('Unknown action.')
  if command!='location':log(m,f'{command.title()} · {key} #{pk}')
 return JsonResponse({'ok':True})
@api
def file(r,kind,pk):
 key={'material':'materials','submission':'submissions'}.get(kind)
 if not key:raise Problem('Not found',404)
 obj=getobj(r.member,key,pk)
 if not obj.file:raise Problem('File missing',404)
 return FileResponse(obj.file.open('rb'),as_attachment=True,filename=obj.file.name.split('/')[-1])
@api
def settings_update(r):
 if r.method!='POST' or r.member.role!='admin':raise Problem('Admin required.',403)
 d=data(r);s=r.member.school
 for f in ['name','city','year','email']:
  if f in d:setattr(s,f,d[f])
 s.full_clean();s.save();log(r.member,'Updated school settings');return JsonResponse({'ok':True})
def index(r):return FileResponse(open(settings.BASE_DIR/'static'/'index.html','rb'),content_type='text/html')
