from flask import Blueprint, render_template, request, redirect, url_for, jsonify, send_file
from .models import Student, Course, Attendance
from . import db
from datetime import date, datetime
from sqlalchemy import case
import io
import csv
from openpyxl import Workbook

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    return render_template('index.html')

# Students
@bp.route('/students', methods=['GET', 'POST'])
def students():
    if request.method == 'POST':
        name = request.form.get('name')
        roll = request.form.get('roll')
        if name and roll:
            s = Student(name=name, roll=roll)
            db.session.add(s)
            db.session.commit()
            return redirect(url_for('main.students'))
    students = Student.query.all()
    return render_template('students.html', students=students)

# Courses
@bp.route('/courses', methods=['GET', 'POST'])
def courses():
    if request.method == 'POST':
        name = request.form.get('name')
        code = request.form.get('code')
        if name and code:
            c = Course(name=name, code=code)
            db.session.add(c)
            db.session.commit()
            return redirect(url_for('main.courses'))
    courses = Course.query.all()
    return render_template('courses.html', courses=courses)

# Mark attendance for course on a given date
@bp.route('/attendance/<int:course_id>', methods=['GET', 'POST'])
def attendance(course_id):
    course = Course.query.get_or_404(course_id)
    students = Student.query.all()
    if request.method == 'POST':
        att_date = request.form.get('date') or str(date.today())
        for student in students:
            key = f"present_{student.id}"
            present = True if request.form.get(key) == 'on' else False
            a = Attendance(student_id=student.id, course_id=course.id, date=att_date, present=present)
            db.session.add(a)
        db.session.commit()
        return redirect(url_for('main.courses'))
    return render_template('attendance.html', course=course, students=students)

def parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except ValueError:
        return None


def attendance_filter(start_date, end_date):
    query = Attendance.query
    if start_date:
        query = query.filter(Attendance.date >= start_date)
    if end_date:
        query = query.filter(Attendance.date <= end_date)
    return query


@bp.route('/analytics')
def analytics():
    start_date = parse_date(request.args.get('start_date'))
    end_date = parse_date(request.args.get('end_date'))
    attendance_query = attendance_filter(start_date, end_date)

    students = Student.query.all()
    courses = Course.query.all()
    student_stats = []
    for student in students:
        total = attendance_query.filter_by(student_id=student.id).count()
        present = attendance_query.filter_by(student_id=student.id, present=True).count()
        absent = total - present
        percent = round((present / total) * 100, 1) if total else 0
        student_stats.append({
            'name': student.name,
            'roll': student.roll,
            'present': present,
            'absent': absent,
            'total': total,
            'percent': percent
        })
    course_stats = []
    for course in courses:
        total = attendance_query.filter_by(course_id=course.id).count()
        present = attendance_query.filter_by(course_id=course.id, present=True).count()
        absent = total - present
        percent = round((present / total) * 100, 1) if total else 0
        course_stats.append({
            'name': course.name,
            'code': course.code,
            'present': present,
            'absent': absent,
            'total': total,
            'percent': percent
        })

    top_course = None
    if course_stats:
        top_course = max(course_stats, key=lambda item: (item['percent'], item['present']))

    date_rows = attendance_query.order_by(Attendance.date).all()
    date_summary_dict = {}
    for row in date_rows:
        key = row.date.isoformat()
        if key not in date_summary_dict:
            date_summary_dict[key] = {'present': 0, 'total': 0}
        date_summary_dict[key]['total'] += 1
        if row.present:
            date_summary_dict[key]['present'] += 1

    date_labels = []
    date_present = []
    date_percent = []
    for date_key in sorted(date_summary_dict.keys()):
        date_labels.append(date_key)
        present = date_summary_dict[date_key]['present']
        total = date_summary_dict[date_key]['total']
        date_present.append(present)
        date_percent.append(round((present / total) * 100, 1) if total else 0)

    total_present = attendance_query.filter_by(present=True).count()
    total_records = attendance_query.count()
    total_absent = total_records - total_present

    return render_template(
        'analytics.html',
        student_stats=student_stats,
        course_stats=course_stats,
        top_course=top_course,
        total_present=total_present,
        total_absent=total_absent,
        date_labels=date_labels,
        date_present=date_present,
        date_percent=date_percent,
        start_date=start_date,
        end_date=end_date
    )


@bp.route('/analytics/export')
def analytics_export():
    file_type = request.args.get('format', 'csv').lower()
    start_date = parse_date(request.args.get('start_date'))
    end_date = parse_date(request.args.get('end_date'))
    attendance_query = attendance_filter(start_date, end_date).order_by(Attendance.date.asc())

    rows = []
    for a in attendance_query.all():
        rows.append({
            'date': a.date.isoformat(),
            'student': a.student.name,
            'roll': a.student.roll,
            'course': a.course.code,
            'course_name': a.course.name,
            'present': 'Yes' if a.present else 'No'
        })

    if file_type == 'xlsx':
        output = io.BytesIO()
        wb = Workbook()
        ws = wb.active
        ws.title = 'Attendance'
        ws.append(['Date', 'Student', 'Roll', 'Course', 'Course Name', 'Present'])
        for row in rows:
            ws.append([row['date'], row['student'], row['roll'], row['course'], row['course_name'], row['present']])
        wb.save(output)
        output.seek(0)
        filename = f'attendance_export_{file_type}.xlsx'
        return send_file(output, download_name=filename, as_attachment=True, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Student', 'Roll', 'Course', 'Course Name', 'Present'])
    for row in rows:
        writer.writerow([row['date'], row['student'], row['roll'], row['course'], row['course_name'], row['present']])
    output.seek(0)
    filename = 'attendance_export.csv'
    return send_file(io.BytesIO(output.getvalue().encode('utf-8')), download_name=filename, as_attachment=True, mimetype='text/csv')


@bp.route('/status')
def status():
    return jsonify({
        'status': 'ok',
        'students': Student.query.count(),
        'courses': Course.query.count(),
        'attendance_records': Attendance.query.count()
    })
