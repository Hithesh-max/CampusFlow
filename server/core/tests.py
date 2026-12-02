from django.test import TestCase,Client
from django.core.management import call_command
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from datetime import timedelta
from .models import *
class WorkflowTests(TestCase):
 @classmethod
 def setUpTestData(cls):call_command('seed',verbosity=0)
 def client_for(self,role,school='northstar'):
  c=Client();r=c.post('/api/auth',{'school':school,'role':role,'username':f'{school}.{role}','password':'Campus12345!'},content_type='application/json');self.assertEqual(r.status_code,200);return c
 def post(self,c,url,d={}):return c.post('/api/'+url,d,content_type='application/json')
 def test_school_boundary_and_role(self):
  c=self.client_for('admin');d=c.get('/api/state').json();self.assertEqual(len(d['students']),12)
  other=Student.objects.filter(school__code='riverside').first()
  self.assertEqual(c.patch(f'/api/students/{other.id}',{'name':'Bad'},content_type='application/json').status_code,404)
  p=self.client_for('parent');self.assertEqual(len(p.get('/api/state').json()['students']),1);self.assertEqual(self.post(p,'payments',{'amount':1}).status_code,403)
 def test_attendance_saved_and_parent_sees(self):
  c=self.client_for('teacher');s=School.objects.get(code='northstar');l=Lesson.objects.filter(school=s,classroom__name='8 - A').first();roster=list(Student.objects.filter(classroom=l.classroom))
  rows={str(x.id):'Present' for x in roster};rows[str(roster[0].id)]='Absent'
  r=self.post(c,f'lessons/{l.id}/attendance',{'rows':rows,'date':timezone.localdate().isoformat()});self.assertEqual(r.status_code,200,r.content)
  self.post(c,f'lessons/{l.id}/attendance',{'rows':rows,'date':timezone.localdate().isoformat()})
  self.assertEqual(Attendance.objects.filter(lesson=l,date=timezone.localdate()).count(),4)
  p=self.client_for('parent');self.assertTrue(any(a['status']=='Absent' and a['date']==timezone.localdate().isoformat() for a in p.get('/api/state').json()['attendance']))
 def test_student_admission_and_cross_school_relation(self):
  c=self.client_for('admin');cl=Classroom.objects.filter(school__code='northstar').first();d={'name':'Test Child','admission':'TEST-1','classroom_id':cl.id,'guardian':'Parent','status':'Active'}
  r=self.post(c,'students',d);self.assertEqual(r.status_code,200,r.content)
  self.assertEqual(self.post(c,'students',d).status_code,400)
  d['admission']='TEST-2';d['classroom_id']=Classroom.objects.filter(school__code='riverside').first().id
  self.assertEqual(self.post(c,'students',d).status_code,400)
 def test_assignment_and_grading(self):
  student=self.client_for('student');a=Assignment.objects.filter(school__code='northstar').first()
  self.assertEqual(self.post(student,f'assignments/{a.id}/submit',{'text':'My response'}).status_code,200)
  sub=Submission.objects.get(assignment=a);teacher=self.client_for('teacher')
  self.assertEqual(self.post(teacher,f'submissions/{sub.id}/grade',{'score':18,'feedback':'Well reasoned'}).status_code,200)
  self.assertEqual(self.client_for('parent').get('/api/state').json()['submissions'][0]['score'],'18.00')
 def test_quiz_answer_key_hidden_and_timer(self):
  c=self.client_for('student');d=c.get('/api/state').json();q=d['quizzes'][0];self.assertNotIn('answer',q['questions'][0])
  r=self.post(c,f'quizzes/{q["id"]}/start').json();pk=r['attempt']['id']
  self.post(c,f'quizzes/{q["id"]}/answer',{'answers':{'0':2}})
  Attempt.objects.filter(pk=pk).update(started=timezone.now()-timedelta(hours=1))
  r=self.post(c,f'quizzes/{q["id"]}/finish',{'answers':{'0':2,'1':1,'2':2}}).json()
  self.assertEqual(r['attempt']['score'],1);self.assertEqual(r['attempt']['status'],'Completed')
 def test_marks_approval_and_publication(self):
  c=self.client_for('teacher');s=School.objects.get(code='northstar');cl=Classroom.objects.filter(school=s).first();r=self.post(c,'exams',{'title':'New exam','subject':'Science','maximum':50,'classroom_id':cl.id});self.assertEqual(r.status_code,200,r.content);eid=r.json()['record']['id']
  ms={str(x.id):42 for x in Student.objects.filter(classroom=cl)}
  self.assertEqual(self.post(c,f'exams/{eid}/marks',{'marks':ms}).status_code,200)
  self.assertEqual(self.post(c,f'exams/{eid}/submit').status_code,200)
  self.assertEqual(self.post(c,f'exams/{eid}/approve').status_code,403)
  p=self.client_for('parent');self.assertNotIn(eid,[x['id'] for x in p.get('/api/state').json()['exams']])
  a=self.client_for('admin');self.assertEqual(self.post(a,f'exams/{eid}/approve').status_code,200);self.assertEqual(self.post(a,f'exams/{eid}/publish').status_code,200)
  self.assertIn(eid,[x['id'] for x in p.get('/api/state').json()['exams']])
 def test_fee_exact_collection_and_duplicate_reference(self):
  c=self.client_for('admin');s=Student.objects.filter(school__code='northstar').first();d={'student_id':s.id,'amount':'123.45','reference':'TEST-UNIQUE','mode':'Cash'}
  r=self.post(c,'payments',d);self.assertEqual(r.status_code,200,r.content);self.assertEqual(str(Payment.objects.get(reference='TEST-UNIQUE').amount),'123.45')
  self.assertEqual(self.post(c,'payments',d).status_code,400)
 def test_hostel_allocation_and_leave(self):
  c=self.client_for('admin');b=Bed.objects.filter(school__code='northstar',student=None).first();s=Student.objects.filter(school__code='northstar',bed=None).first()
  self.assertEqual(self.post(c,f'beds/{b.id}/allocate',{'student_id':s.id}).status_code,200)
  self.assertEqual(self.post(c,f'beds/{b.id}/allocate',{'student_id':s.id}).status_code,400)
  l=Leave.objects.filter(school__code='northstar').first()
  for command in ['approve','checkout','checkin']:self.assertEqual(self.post(c,f'leaves/{l.id}/{command}').status_code,200)
  l.refresh_from_db();self.assertEqual(l.status,'Returned')
 def test_driver_assignment_location_and_end(self):
  c=self.client_for('driver');b=Bus.objects.filter(school__code='northstar',driver='Suresh Kumar').first();other=Bus.objects.filter(school=b.school).exclude(pk=b.pk).first()
  self.assertEqual(self.post(c,f'buses/{other.id}/start').status_code,404)
  self.assertEqual(self.post(c,f'buses/{b.id}/start').status_code,200)
  t=Trip.objects.get(bus=b,status='Active')
  self.assertEqual(self.post(c,f'trips/{t.id}/location',{'latitude':12.9,'longitude':74.85,'accuracy':8}).status_code,200)
  self.assertEqual(self.post(c,f'trips/{t.id}/end').status_code,200)
  self.assertEqual(self.post(c,f'trips/{t.id}/location',{'latitude':12.9,'longitude':74.85}).status_code,403)
 def test_file_download_is_scoped(self):
  c=self.client_for('teacher');cl=Classroom.objects.filter(school__code='northstar').first()
  r=c.post('/api/materials',{'title':'Uploaded note','subject':'English','classroom_id':cl.id,'description':'A note','file':SimpleUploadedFile('note.txt',b'Private class note')})
  self.assertEqual(r.status_code,200,r.content);url=r.json()['record']['file']
  self.assertEqual(c.get(url).status_code,200)
  self.assertEqual(self.client_for('admin','riverside').get(url).status_code,404)
