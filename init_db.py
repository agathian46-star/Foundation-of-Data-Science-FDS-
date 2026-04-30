from app import create_app, db
from app.models import Student, Course, Attendance
from datetime import date

app = create_app()

with app.app_context():
    db.create_all()
    # add sample students and courses if none exist
    if Student.query.count() == 0:
        s1 = Student(name='Alice Johnson', roll='A001')
        s2 = Student(name='Bob Smith', roll='A002')
        db.session.add_all([s1, s2])
    if Course.query.count() == 0:
        c1 = Course(name='Calculus', code='MATH101')
        c2 = Course(name='Physics', code='PHY101')
        db.session.add_all([c1, c2])
    db.session.commit()

    # add a couple of sample attendance records if none exist
    if Attendance.query.count() == 0:
        students = Student.query.all()
        courses = Course.query.all()
        today = date.today()
        for s in students:
            for c in courses:
                a = Attendance(student_id=s.id, course_id=c.id, date=today, present=True)
                db.session.add(a)
        db.session.commit()

    print('Database initialized (attendance.db) and sample data added.')
