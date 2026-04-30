from . import db
from datetime import date

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    roll = db.Column(db.String(64), unique=True, nullable=False)

    def __repr__(self):
        return f"<Student {self.name}>"

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    code = db.Column(db.String(32), unique=True, nullable=False)

    def __repr__(self):
        return f"<Course {self.code}>"

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    date = db.Column(db.Date, default=date.today, nullable=False)
    present = db.Column(db.Boolean, default=True)

    student = db.relationship('Student', backref='attendances')
    course = db.relationship('Course', backref='attendances')

    def __repr__(self):
        return f"<Attendance {self.student_id} {self.course_id} {self.date} {self.present}>"
