# Accuknox Django Trainee Assignment

**Candidate:** Afnan Abdul Rahiman  
**Framework:** Django  
**Language:** Python

# Topic 1: Django Signals

## Question 1: Are Django signals synchronous or asynchronous by default?

**Answer:**

Django signals execute synchronously by default when using synchronous receivers.

The sender waits for the receiver to complete before continuing its execution.

**Implementation:**

The `post_save` signal is connected to the Student model. Inside the receiver, `time.sleep(3)` introduces a three-second delay.

When a student is created, the signal receiver executes before the next statement in the calling view.

**Code – `core/signals.py`:**

```python
import time

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Student


@receiver(post_save, sender=Student)
def student_created(sender, instance, created, **kwargs):
    if created and instance.name == "Afnan":
        print("Signal receiver started")
        time.sleep(3)
        print("Signal receiver finished")
```

**Code – `core/views.py`:**

```python
from django.http import HttpResponse
from .models import Student


def question_one(request):
    print("Before saving student")

    Student.objects.create(name="Afnan")

    print("After saving student")

    return HttpResponse(
        "Question 1: Check terminal for execution order."
    )
```

**Observed Output:**

```text
Before saving student
Signal receiver started
Signal receiver finished
After saving student
```

**Conclusion:**

The output demonstrates that the calling code waits for the signal receiver to finish executing. Therefore, synchronous signal receivers execute synchronously by default.

---

## Question 2: Do Django signals run in the same thread as the caller?

**Answer:**

Yes. Synchronous Django signal receivers execute in the same thread as the caller that triggers the signal.

**Implementation:**

Python's `threading.get_ident()` method is used to retrieve the identifier of the currently executing thread.

The thread ID is printed in both the calling view and the signal receiver when a Student instance is created.

**Code – `core/signals.py`:**

```python
import threading


@receiver(post_save, sender=Student)
def student_thread_check(sender, instance, created, **kwargs):
    if created and instance.name == "Thread Test":
        print(
            "Receiver thread ID:",
            threading.get_ident()
        )
```

**Code – `core/views.py`:**

```python
import threading


def question_two(request):
    print(
        "Caller thread ID:",
        threading.get_ident()
    )

    Student.objects.create(name="Thread Test")

    return HttpResponse(
        "Question 2: Check terminal for thread IDs."
    )
```

**Observed Output:**

```text
Caller thread ID: 140234567890432
Receiver thread ID: 140234567890432
```

*Note: The actual thread IDs may differ between executions.*

**Conclusion:**

Both thread identifiers are identical, demonstrating that the synchronous signal receiver executes in the same thread as the calling code.

---

## Question 3: By default, do Django signals run in the same database transaction as the caller?

**Answer:**

Django signal receivers do not automatically create a separate database transaction.

When a signal receiver performs database operations inside an active `transaction.atomic()` block, those operations participate in the caller's transaction when they use the same database connection.

If the transaction is rolled back, the database changes made by the signal receiver are also rolled back.

**Implementation:**

A `post_save` signal is connected to the Student model. When a Student instance is created, the signal receiver automatically creates a corresponding StudentLog record.

Both operations are performed inside a `transaction.atomic()` block.

An exception is deliberately raised after creating the Student to trigger a rollback.

**Code – `core/models.py`:**

```python
from django.db import models


class Student(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class StudentLog(models.Model):
    message = models.CharField(max_length=200)

    def __str__(self):
        return self.message
```

**Code – `core/signals.py`:**

```python
@receiver(post_save, sender=Student)
def create_student_log(sender, instance, created, **kwargs):
    if created and instance.name == "Transaction Test":
        StudentLog.objects.create(
            message=f"{instance.name} was created"
        )

        print("Student log created")
```

**Code – `core/views.py`:**

```python
from django.db import transaction
from .models import Student, StudentLog


def question_three(request):
    try:
        with transaction.atomic():

            Student.objects.create(
                name="Transaction Test"
            )

            print("Student created")

            print(
                "Logs inside transaction:",
                StudentLog.objects.filter(
                    message="Transaction Test was created"
                ).count()
            )

            raise Exception("Testing rollback")

    except Exception:
        print("Transaction rolled back")

    print(
        "Students after rollback:",
        Student.objects.filter(
            name="Transaction Test"
        ).count()
    )

    print(
        "Logs after rollback:",
        StudentLog.objects.filter(
            message="Transaction Test was created"
        ).count()
    )

    return HttpResponse(
        "Question 3: Check terminal for transaction results."
    )
```

**Observed Output:**

```text
Student log created
Student created
Logs inside transaction: 1
Transaction rolled back
Students after rollback: 0
Logs after rollback: 0
```

**Conclusion:**

The output demonstrates that both the Student record and the StudentLog record are rolled back when the transaction fails.

Therefore, database operations performed by synchronous signal receivers participate in the caller's active transaction when they use the same database connection.

---

# Topic 2: Custom Classes in Python

## Question 4: Create a Rectangle class

**Requirements:**

1. The class should require `length: int` and `width: int` during initialization.
2. An instance of the class should be iterable.
3. Iteration should first yield `{'length': <value>}` followed by `{'width': <value>}`.

**Answer:**

A custom `Rectangle` class is implemented using Python's `__init__()` and `__iter__()` special methods.

The `__init__()` method initializes the object with length and width.

The `__iter__()` method makes the instance iterable, while the `yield` keyword produces the required dictionaries one at a time.

**Implementation – `core/rectangle.py`:**

```python
class Rectangle:

    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {"length": self.length}
        yield {"width": self.width}
```

**Testing:**

```python
from core.rectangle import Rectangle

rectangle = Rectangle(10, 5)

for item in rectangle:
    print(item)
```

**Observed Output:**

```text
{'length': 10}
{'width': 5}
```

**Conclusion:**

The output demonstrates that the Rectangle instance is iterable and produces the required dictionaries in the correct order.

The `yield` keyword allows the method to produce values one at a time using a generator.

---

# Project Configuration

## Signal Registration

To ensure that Django loads the signal receivers when the application starts, the signals are imported through the application's `ready()` method.

**Code – `core/apps.py`:**

```python
from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        import core.signals
```

**Code – `accuknox_project/settings.py`:**

Add the application configuration to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # Default Django applications
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Custom application
    'core.apps.CoreConfig',
]
```

## URL Configuration

**Code – `core/urls.py`:**

```python
from django.urls import path
from . import views


urlpatterns = [
    path('question-1/', views.question_one),
    path('question-2/', views.question_two),
    path('question-3/', views.question_three),
]
```
##
**Code – `accuknox_project/urls.py`:**

```python
from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
]
```

## Complete Signal Implementation

**Code – `core/signals.py`:**

```python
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
```




## How to Run the Project

### Prerequisites
- Python 3.x
- pip

### Installation

1. Clone the repository:

```bash
git clone https://github.com/3fnan/accuknox-django-assignment.git
cd accuknox-django-assignment
```

2. Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Apply database migrations:

```bash
python manage.py migrate
```

5. Start the development server:

```bash
python manage.py runserver
```

### Testing the Questions

Once the server is running, visit:

- Q1: `http://127.0.0.1:8000/question-1/`
- Q2: `http://127.0.0.1:8000/question-2/`
- Q3: `http://127.0.0.1:8000/question-3/`

Check the terminal for the execution order, thread identifiers and transaction results.

### Rectangle Class

Test the Rectangle class using Django shell:

```bash
python manage.py shell
```

```python
from core.rectangle import Rectangle

rectangle = Rectangle(10, 5)

for item in rectangle:
    print(item)
```

Expected output:

```text
{'length': 10}
{'width': 5}
```