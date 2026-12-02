from django.core.management.base import BaseCommand,CommandError
from django.contrib.auth.models import User
from getpass import getpass
from core.models import School,Student,Classroom,Membership
class Command(BaseCommand):
 help='Create an individual development account and school membership.'
 def add_arguments(self,p):
  p.add_argument('--school',required=True);p.add_argument('--username',required=True);p.add_argument('--name',required=True)
  p.add_argument('--role',choices=['admin','teacher','student','parent','driver'],required=True)
  p.add_argument('--student',type=int);p.add_argument('--classroom',type=int)
 def handle(self,*args,**o):
  try:s=School.objects.get(code=o['school'])
  except School.DoesNotExist:raise CommandError('School not found.')
  student=Student.objects.filter(school=s,pk=o.get('student')).first()
  cl=Classroom.objects.filter(school=s,pk=o.get('classroom')).first()
  if o['role'] in ['student','parent'] and not student:raise CommandError('Use --student with an existing student ID in this school.')
  if o['role']=='teacher' and not cl:raise CommandError('Use --classroom with an existing class ID.')
  if User.objects.filter(username=o['username']).exists():raise CommandError('Username already exists.')
  pw=getpass('Password (10+ characters): ')
  if len(pw)<10:raise CommandError('Password is too short.')
  u=User.objects.create_user(o['username'],password=pw)
  Membership.objects.create(school=s,user=u,role=o['role'],display_name=o['name'],student=student,classroom=cl or (student.classroom if student else None))
  self.stdout.write('Account created. For drivers, use this exact display name on the bus assignment.')
