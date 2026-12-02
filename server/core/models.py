from django.db import models
from django.contrib.auth.models import User
class School(models.Model):
 name=models.CharField(max_length=150)
 code=models.SlugField(unique=True)
 city=models.CharField(max_length=100,blank=True)
 year=models.CharField(max_length=20,default='2026-27')
 email=models.EmailField(blank=True)
class Owned(models.Model):
 school=models.ForeignKey(School,on_delete=models.CASCADE)
 created_at=models.DateTimeField(auto_now_add=True)
 class Meta: abstract=True
class Classroom(Owned):
 name=models.CharField(max_length=50)
 room=models.CharField(max_length=40,blank=True)
 teacher=models.CharField(max_length=100,blank=True)
 capacity=models.PositiveIntegerField(default=40)
 class Meta: constraints=[models.UniqueConstraint(fields=['school','name'],name='school_class')]
class Student(Owned):
 name=models.CharField(max_length=100)
 admission=models.CharField(max_length=40)
 classroom=models.ForeignKey(Classroom,on_delete=models.PROTECT)
 guardian=models.CharField(max_length=100,blank=True)
 email=models.EmailField(blank=True)
 phone=models.CharField(max_length=30,blank=True)
 status=models.CharField(max_length=20,default='Active')
 class Meta: constraints=[models.UniqueConstraint(fields=['school','admission'],name='school_admission')]
class Membership(Owned):
 user=models.ForeignKey(User,on_delete=models.CASCADE)
 role=models.CharField(max_length=20)
 display_name=models.CharField(max_length=100)
 student=models.ForeignKey(Student,on_delete=models.SET_NULL,null=True,blank=True)
 classroom=models.ForeignKey(Classroom,on_delete=models.SET_NULL,null=True,blank=True)
 class Meta: constraints=[models.UniqueConstraint(fields=['school','user','role'],name='school_user_role')]
class Lesson(Owned):
 classroom=models.ForeignKey(Classroom,on_delete=models.PROTECT)
 subject=models.CharField(max_length=100)
 teacher=models.CharField(max_length=100)
 weekday=models.CharField(max_length=15,default='Monday')
 start=models.CharField(max_length=5,default='09:00')
 end=models.CharField(max_length=5,default='09:45')
 room=models.CharField(max_length=40,blank=True)
class Attendance(Owned):
 lesson=models.ForeignKey(Lesson,on_delete=models.PROTECT)
 student=models.ForeignKey(Student,on_delete=models.PROTECT)
 date=models.DateField()
 status=models.CharField(max_length=20)
 class Meta: constraints=[models.UniqueConstraint(fields=['lesson','student','date'],name='period_student')]
class Material(Owned):
 classroom=models.ForeignKey(Classroom,on_delete=models.PROTECT)
 title=models.CharField(max_length=150)
 subject=models.CharField(max_length=80)
 description=models.TextField(blank=True)
 link=models.URLField(blank=True)
 file=models.FileField(upload_to='materials/',blank=True)
class Assignment(Owned):
 classroom=models.ForeignKey(Classroom,on_delete=models.PROTECT)
 title=models.CharField(max_length=150)
 subject=models.CharField(max_length=80)
 instructions=models.TextField(blank=True)
 due=models.DateTimeField()
 maximum=models.PositiveIntegerField(default=100)
class Submission(Owned):
 assignment=models.ForeignKey(Assignment,on_delete=models.CASCADE)
 student=models.ForeignKey(Student,on_delete=models.PROTECT)
 text=models.TextField(blank=True)
 file=models.FileField(upload_to='submissions/',blank=True)
 score=models.DecimalField(max_digits=7,decimal_places=2,null=True,blank=True)
 feedback=models.TextField(blank=True)
 status=models.CharField(max_length=30,default='Submitted')
 class Meta: constraints=[models.UniqueConstraint(fields=['assignment','student'],name='one_submission')]
class Quiz(Owned):
 classroom=models.ForeignKey(Classroom,on_delete=models.PROTECT)
 title=models.CharField(max_length=150)
 subject=models.CharField(max_length=80)
 minutes=models.PositiveIntegerField(default=15)
 questions=models.JSONField(default=list)
class Attempt(Owned):
 quiz=models.ForeignKey(Quiz,on_delete=models.PROTECT)
 student=models.ForeignKey(Student,on_delete=models.PROTECT)
 started=models.DateTimeField(auto_now_add=True)
 answers=models.JSONField(default=dict)
 score=models.IntegerField(null=True)
 status=models.CharField(max_length=20,default='In progress')
 class Meta: constraints=[models.UniqueConstraint(fields=['quiz','student'],name='quiz_attempt')]
class Exam(Owned):
 classroom=models.ForeignKey(Classroom,on_delete=models.PROTECT)
 title=models.CharField(max_length=150)
 subject=models.CharField(max_length=80)
 maximum=models.PositiveIntegerField(default=100)
 status=models.CharField(max_length=20,default='Draft')
class Mark(Owned):
 exam=models.ForeignKey(Exam,on_delete=models.CASCADE)
 student=models.ForeignKey(Student,on_delete=models.PROTECT)
 score=models.DecimalField(max_digits=7,decimal_places=2)
 class Meta: constraints=[models.UniqueConstraint(fields=['exam','student'],name='exam_student')]
class Notice(Owned):
 title=models.CharField(max_length=150)
 body=models.TextField()
 audience=models.CharField(max_length=80,default='School')
 priority=models.CharField(max_length=20,default='Normal')
class Charge(Owned):
 student=models.ForeignKey(Student,on_delete=models.PROTECT)
 title=models.CharField(max_length=120)
 amount=models.DecimalField(max_digits=12,decimal_places=2)
 due=models.DateField()
class Payment(Owned):
 student=models.ForeignKey(Student,on_delete=models.PROTECT)
 amount=models.DecimalField(max_digits=12,decimal_places=2)
 mode=models.CharField(max_length=30,default='Bank transfer')
 reference=models.CharField(max_length=100)
 class Meta: constraints=[models.UniqueConstraint(fields=['school','reference'],name='payment_reference')]
class Bus(Owned):
 name=models.CharField(max_length=50)
 vehicle=models.CharField(max_length=30)
 route=models.CharField(max_length=120)
 driver=models.CharField(max_length=100)
 capacity=models.PositiveIntegerField(default=40)
 students=models.ManyToManyField(Student,blank=True)
class Trip(Owned):
 bus=models.ForeignKey(Bus,on_delete=models.PROTECT)
 status=models.CharField(max_length=20,default='Active')
 latitude=models.FloatField(null=True)
 longitude=models.FloatField(null=True)
 accuracy=models.FloatField(null=True)
 updated=models.DateTimeField(null=True)
class Bed(Owned):
 name=models.CharField(max_length=80)
 building=models.CharField(max_length=80)
 student=models.OneToOneField(Student,on_delete=models.SET_NULL,null=True,blank=True)
 class Meta: constraints=[models.UniqueConstraint(fields=['school','name','building'],name='bed_name')]
class Leave(Owned):
 student=models.ForeignKey(Student,on_delete=models.PROTECT)
 reason=models.TextField()
 start=models.DateField()
 end=models.DateField()
 status=models.CharField(max_length=20,default='Pending')
class Complaint(Owned):
 student=models.ForeignKey(Student,on_delete=models.PROTECT)
 title=models.CharField(max_length=120)
 detail=models.TextField()
 status=models.CharField(max_length=20,default='Open')
class Audit(Owned):
 actor=models.CharField(max_length=100)
 action=models.CharField(max_length=200)
