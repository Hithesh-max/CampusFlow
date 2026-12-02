from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from core.models import *
class Command(BaseCommand):
 help='Create fictional review schools and accounts. Safe to rerun.'
 def handle(self,*args,**opts):
  if School.objects.filter(code='northstar').exists():self.stdout.write('Seed already present.');return
  for code,name,city in [('northstar','Northstar Academy','Mangaluru'),('riverside','Riverside School','Udupi')]:
   s=School.objects.create(code=code,name=name,city=city,email=f'office@{code}.example')
   cs=[Classroom.objects.create(school=s,name=n,room=f'A-{101+i}',teacher=['Ananya Rao','Vikram Shetty','Meera Nair'][i],capacity=40) for i,n in enumerate(['8 - A','9 - A','10 - B'])]
   names=['Aarav Rao','Diya Shetty','Ishaan Kumar','Anika Nair','Kabir Shah','Saanvi Pai','Arjun Bhat','Mira Joseph','Vihaan Das','Riya Kapoor','Aditya Sen','Tara Iyer']
   ss=[Student.objects.create(school=s,name=n,admission=f'NS-{801+i}',classroom=cs[i//4],guardian=['Priya Rao','Rohan Shetty','Ramesh Kumar','Asha Nair'][i%4],email=f'student{i}@example.test',phone='90000 00000') for i,n in enumerate(names)]
   for role,display in [('admin','Ananya Rao'),('teacher','Vikram Shetty'),('student','Aarav Rao'),('parent','Priya Rao'),('driver','Suresh Kumar')]:
    username=f'{code}.{role}';u=User.objects.create_user(username,password='Campus12345!')
    Membership.objects.create(school=s,user=u,role=role,display_name=display,student=ss[0] if role in ['student','parent'] else None,classroom=cs[0] if role!='driver' else None)
   for c in cs:
    for i,(sub,time) in enumerate([('Mathematics','09:00'),('Science','10:00'),('English','11:00'),('Computer Science','13:00')]):
     for day in ['Monday','Tuesday','Wednesday','Thursday','Friday']:
      Lesson.objects.create(school=s,classroom=c,subject=sub,teacher=['Vikram Shetty','Meera Nair','Ananya Rao','Rohan Pai'][i],weekday=day,start=time,end=time[:2]+':45',room=c.room)
   today=timezone.localdate()
   for offset in range(1,15):
    dt=today-timedelta(days=offset)
    for lesson in Lesson.objects.filter(school=s,weekday=dt.strftime('%A')):
     for stu in Student.objects.filter(classroom=lesson.classroom):Attendance.objects.create(school=s,lesson=lesson,student=stu,date=dt,status='Absent' if (stu.id+offset)%13==0 else 'Present')
   for c in cs:
    Material.objects.create(school=s,classroom=c,title='A clearer look at quadratic equations',subject='Mathematics',description='Review factorisation, the discriminant, and worked examples before your next class.')
    Assignment.objects.create(school=s,classroom=c,title='Patterns in the world around us',subject='Mathematics',instructions='Find three examples of mathematical patterns. Explain each example and submit your observations.',due=timezone.now()+timedelta(days=3),maximum=20)
    Assignment.objects.create(school=s,classroom=c,title='Build a sustainable neighbourhood',subject='Science',instructions='Describe a sustainable neighbourhood in 300 words. Include energy, water and transport.',due=timezone.now()+timedelta(days=6),maximum=25)
    Quiz.objects.create(school=s,classroom=c,title='Quick check: numbers & patterns',subject='Mathematics',minutes=10,questions=[{'text':'What is the next prime after 7?','options':['9','10','11','12'],'answer':2},{'text':'The square of 12 is...','options':['24','144','122','124'],'answer':1},{'text':'Which number is divisible by 3?','options':['14','22','27','31'],'answer':2}])
    ex=Exam.objects.create(school=s,classroom=c,title='Term 1 assessment',subject='Mathematics',maximum=100,status='Published')
    for stu in Student.objects.filter(classroom=c):Mark.objects.create(school=s,exam=ex,student=stu,score=78+(stu.id%19))
   for i,stu in enumerate(ss):
    Charge.objects.create(school=s,student=stu,title='Term 2 tuition',amount=18000,due=today+timedelta(days=12))
    Charge.objects.create(school=s,student=stu,title='School transport',amount=2400,due=today+timedelta(days=12))
    Payment.objects.create(school=s,student=stu,amount=10000+(i%3)*2500,mode='Bank transfer',reference=f'SEED-{stu.id}')
   for title,body,priority in [('A new month, a fresh start','December academic calendar is ready. Please review upcoming assessments and activities.','Normal'),('Parent-teacher conversations','Meet your child’s teachers on Saturday, 10:00 AM to 1:00 PM. Contact the school office to book a slot.','Important'),('Inter-house science showcase','Bring your ideas to life! Project registrations close this Friday.','Normal')]:Notice.objects.create(school=s,title=title,body=body,priority=priority)
   bus=Bus.objects.create(school=s,name='Bus 07',vehicle='KA 19 AB 2047',route='North route · Kadri - Bejai - Campus',driver='Suresh Kumar',capacity=32);bus.students.set(ss[:5])
   Bus.objects.create(school=s,name='Bus 12',vehicle='KA 19 AC 1024',route='South route · Attavar - Campus',driver='Mahesh Pai',capacity=36)
   for i in range(8):Bed.objects.create(school=s,name=f'{201+i//2}-{chr(65+i%2)}',building='Maple House',student=ss[i] if i<4 else None)
   Leave.objects.create(school=s,student=ss[0],reason='Family visit over the weekend',start=today+timedelta(days=2),end=today+timedelta(days=3))
   Complaint.objects.create(school=s,student=ss[1],title='Reading lamp needs replacement',detail='The study desk lamp in room 201 is not working.')
   Audit.objects.create(school=s,actor='System',action='Fictional school workspace initialized')
  self.stdout.write('Created Northstar and Riverside. Password: Campus12345!')
