import time
import threading

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Student, StudentLog


# Question 1: Demonstrate synchronous execution
@receiver(post_save, sender=Student)
def student_created(sender, instance, created, **kwargs):
    if created and instance.name == "Afnan":
        print("Signal receiver started")

        time.sleep(3)

        print("Signal receiver finished")


# Question 2: Demonstrate execution in the same thread
@receiver(post_save, sender=Student)
def student_thread_check(sender, instance, created, **kwargs):
    if created and instance.name == "Thread Test":
        print(
            "Receiver thread ID:",
            threading.get_ident()
        )


# Question 3: Demonstrate database transaction behaviour
@receiver(post_save, sender=Student)
def create_student_log(sender, instance, created, **kwargs):
    if created and instance.name == "Transaction Test":
        StudentLog.objects.create(
            message=f"{instance.name} was created"
        )

        print("Student log created")