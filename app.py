from flask import Flask, render_template, request, redirect, flash, send_file, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from config import Config
from extensions import db
import models

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)


def _build_pdf_cell(text, base_style):
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph

    style = ParagraphStyle(
        'CellText',
        parent=base_style,
        fontName='Helvetica',
        fontSize=6.5,
        leading=8,
        alignment=TA_CENTER,
        wordWrap='LTR',
        allowWidows=1,
        allowOrphans=1,
    )
    return Paragraph(text, style)


def get_current_user():
    if 'user_id' not in session:
        return None
    return models.User.query.get(session['user_id'])


def ensure_default_admin():
    if not models.User.query.filter_by(username='admin').first():
        db.session.add(models.User(
            username='admin',
            password_hash=generate_password_hash('admin123'),
            group='Admin'
        ))
        db.session.commit()


@app.context_processor
def inject_user():
    current_user = get_current_user()
    return {
        'current_user': current_user,
        'is_admin': bool(current_user and current_user.group == 'Admin'),
        'is_teacher': bool(current_user and current_user.group == 'Teacher'),
    }


@app.before_request
def protect_routes():
    public_endpoints = {'home', 'login', 'logout', 'static'}
    if request.endpoint in public_endpoints or request.path.startswith('/static/'):
        return None

    if 'user_id' not in session:
        flash('Please log in to continue.', 'danger')
        return redirect(url_for('login'))

    user = models.User.query.get(session['user_id'])
    if not user:
        session.clear()
        flash('Session expired. Please log in again.', 'danger')
        return redirect(url_for('login'))

    allowed_teacher_endpoints = {'home', 'my_timetable', 'export_teacher_pdf', 'logout'}
    if user.group == 'Teacher' and request.endpoint not in allowed_teacher_endpoints:
        flash('You do not have permission to access that page.', 'danger')
        return redirect(url_for('home'))

    if user.group == 'Student' and request.endpoint not in {'home', 'logout'}:
        flash('You do not have permission to access that page.', 'danger')
        return redirect(url_for('home'))


# ---------------- INIT ----------------
def create_time_slots():
    from models import TimeSlot

    slots = [
        (1, "09:30", "10:30"),
        (2, "10:35", "11:35"),
        (3, "11:40", "12:40"),
        (4, "13:45", "14:45"),
        (5, "14:50", "15:50"),
        (6, "15:55", "16:55"),
        (7, "17:00", "18:00"),
    ]

    for s in slots:
        if not TimeSlot.query.filter_by(slot_number=s[0]).first():
            db.session.add(TimeSlot(slot_number=s[0], start_time=s[1], end_time=s[2]))

    db.session.commit()


# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template('home.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    ensure_default_admin()

    if request.method == 'POST':
        user = models.User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password_hash, request.form['password']):
            session['user_id'] = user.id
            flash('Welcome back!', 'success')
            if user.group == 'Admin':
                return redirect(url_for('dashboard'))
            return redirect(url_for('home'))

        flash('Invalid username or password.', 'danger')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


@app.route('/users', methods=['GET', 'POST'])
def manage_users():
    user = get_current_user()
    if not user or user.group != 'Admin':
        flash('Only admins can manage users.', 'danger')
        return redirect(url_for('home'))

    if request.method == 'POST':
        group = request.form['group']
        if group not in {'Teacher', 'Student'}:
            flash('User group must be Teacher or Student.', 'danger')
            return redirect(url_for('manage_users'))

        username = request.form['username'].strip()
        if not username:
            flash('Username is required.', 'danger')
            return redirect(url_for('manage_users'))

        if models.User.query.filter_by(username=username).first():
            flash('That username already exists.', 'danger')
            return redirect(url_for('manage_users'))

        teacher = None
        if group == 'Teacher':
            teacher = models.Teacher(name=username, email=f"{username}@college.edu")
            db.session.add(teacher)
            db.session.flush()

        db.session.add(models.User(
            username=username,
            password_hash=generate_password_hash(request.form['password']),
            group=group,
            teacher_id=teacher.id if teacher else None
        ))
        db.session.commit()
        flash('User created successfully.', 'success')
        return redirect(url_for('manage_users'))

    return render_template('admin/users.html', users=models.User.query.order_by(models.User.id).all())


@app.route('/users/<int:user_id>/edit', methods=['POST'])
def edit_user(user_id):
    user = get_current_user()
    if not user or user.group != 'Admin':
        flash('Only admins can edit users.', 'danger')
        return redirect(url_for('home'))

    target = models.User.query.get_or_404(user_id)
    if target.username == 'admin' and target.id != user.id:
        flash('The default admin account cannot be edited here.', 'danger')
        return redirect(url_for('manage_users'))

    username = request.form['username'].strip()
    if not username:
        flash('Username is required.', 'danger')
        return redirect(url_for('manage_users'))

    if models.User.query.filter(models.User.id != target.id, models.User.username == username).first():
        flash('That username is already in use.', 'danger')
        return redirect(url_for('manage_users'))

    target.username = username
    group = request.form['group']
    if group in {'Teacher', 'Student'}:
        target.group = group

    password = request.form.get('password', '').strip()
    if password:
        target.password_hash = generate_password_hash(password)

    if target.group == 'Teacher' and not target.teacher_id:
        teacher = models.Teacher(name=target.username, email=f"{target.username}@college.edu")
        db.session.add(teacher)
        db.session.flush()
        target.teacher_id = teacher.id

    db.session.commit()
    flash('User updated successfully.', 'success')
    return redirect(url_for('manage_users'))


@app.route('/users/<int:user_id>/delete')
def delete_user(user_id):
    user = get_current_user()
    if not user or user.group != 'Admin':
        flash('Only admins can delete users.', 'danger')
        return redirect(url_for('home'))

    target = models.User.query.get_or_404(user_id)
    if target.username == 'admin':
        flash('The default admin account cannot be deleted.', 'danger')
        return redirect(url_for('manage_users'))

    db.session.delete(target)
    db.session.commit()
    flash('User deleted successfully.', 'success')
    return redirect(url_for('manage_users'))


@app.route('/my_timetable')
def my_timetable():
    user = get_current_user()
    if not user or user.group != 'Teacher':
        flash('Only teachers can view their timetable.', 'danger')
        return redirect(url_for('home'))

    teacher_id = user.teacher_id or user.id
    entries = models.Timetable.query.filter_by(teacher_id=teacher_id).all()
    return render_template(
        'my_timetable.html',
        entries=entries,
        days=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
        slots=models.TimeSlot.query.order_by(models.TimeSlot.slot_number).all()
    )


# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    from models import Subject, Teacher, Room, Batch

    return render_template(
        'admin/dashboard.html',
        subjects_count=Subject.query.count(),
        teachers_count=Teacher.query.count(),
        rooms_count=Room.query.count(),
        batches_count=Batch.query.count()
    )


# ---------------- SUBJECTS ----------------
@app.route('/subjects')
def subjects():
    from models import Subject

    subjects = Subject.query.all()
    teachers = models.Teacher.query.all()

    return render_template(
        'admin/subjects.html',
        subjects=subjects,
        teachers=teachers
    )

#----------------- ADD SUBJECT ----------------
@app.route('/add_subject', methods=['POST'])
def add_subject():
    from models import Subject

    db.session.add(Subject(
        name=request.form['name'],
        total_lectures=int(request.form['lectures']),
        is_double=True if request.form.get('is_double') else False,
        room_type=request.form['room_type'],
        teacher_id=request.form.get('teacher_id')  # Optional fixed teacher
    ))
    db.session.commit()
    return redirect('/subjects')

#----------------- EDIT SUBJECT ---------------------
@app.route('/edit_subject/<int:id>', methods=['POST'])
def edit_subject(id):
    from models import Subject

    subject = Subject.query.get(id)

    subject.name = request.form['name']
    subject.total_lectures = int(request.form['lectures'])
    subject.room_type = request.form['room_type']
    subject.teacher_id = request.form.get('teacher_id') or None
    subject.is_double = True if request.form.get('is_double') else False

    db.session.commit()
    return redirect('/subjects')


#---------------- DELETE SUBJECT ----------------
@app.route('/delete_subject/<int:id>')
def delete_subject(id):
    from models import Subject
    subject = Subject.query.get(id)
    if subject is not None:
        db.session.delete(subject)
        db.session.commit()
    return redirect('/subjects')


# ---------------- TEACHERS ----------------
@app.route('/teachers')
def teachers():
    from models import Teacher, Subject

    return render_template(
        'admin/teachers.html',
        teachers=Teacher.query.all(),
        subjects=Subject.query.all()
    )

#----------------------- TEACHER-SUBJECT ASSIGNMENT ----------------
@app.route('/add_teacher', methods=['POST'])
def add_teacher():
    from models import Teacher

    db.session.add(Teacher(
        name=request.form['name'],
        email=request.form['email']
    ))
    db.session.commit()

    return redirect('/teachers')

#---------------- DELETE TEACHER ----------------
@app.route('/delete_teacher/<int:id>')
def delete_teacher(id):
    from models import Teacher
    teacher = Teacher.query.get(id)
    if teacher is not None:
        db.session.delete(teacher)
        db.session.commit()
    return redirect('/teachers')

#----------------------- TEACHER-SUBJECT ASSIGNMENT ----------------
@app.route('/assign_subject', methods=['POST'])
def assign_subject():
    from models import Teacher, Subject

    teacher = Teacher.query.get(request.form['teacher_id'])
    subject = Subject.query.get(request.form['subject_id'])

    if subject not in teacher.subjects:
        teacher.subjects.append(subject)
        db.session.commit()

    return redirect('/teachers')

#----------------------- TEACHER-SUBJECT UNASSIGNMENT ----------------
@app.route('/delete_timetable/<int:id>')
def delete_timetable(id):
    from models import Timetable

    db.session.delete(Timetable.query.get(id))
    db.session.commit()

    flash("🗑️ Entry deleted", "warning")
    return redirect('/timetable')


# ---------------- ROOMS ----------------
@app.route('/rooms')
def rooms():
    from models import Room
    return render_template('admin/rooms.html', rooms=Room.query.all())

#---------------- ADD ROOM ----------------
# @app.route('/add_room', methods=['POST'])
# def add_room():
#     from models import Room

#     db.session.add(Room(
#         name=request.form['name'],
#         type=request.form['type'],
#         capacity=int(request.form['capacity'])
#     ))
#     db.session.commit()

#     return redirect('/rooms')

#---------------- DELETE ROOM ----------------
@app.route('/delete_room/<int:id>')
def delete_room(id):
    from models import Room
    room = Room.query.get(id)
    if room is not None:
        db.session.delete(room)
        db.session.commit()
    return redirect('/rooms')


# ---------------- BATCHES ----------------
@app.route('/batches')
def batches():
    from models import Batch, Subject

    return render_template(
        'admin/batches.html',
        batches=Batch.query.all(),
        subjects=Subject.query.all()
    )

#---------------- ADD BATCH ----------------
@app.route('/add_batch', methods=['POST'])
def add_batch():
    from models import Batch

    db.session.add(Batch(
        name=request.form['name'],
        strength=int(request.form['strength'])
    ))
    db.session.commit()

    return redirect('/batches')

#---------------- DELETE BATCH ----------------
@app.route('/delete_batch/<int:id>')
def delete_batch(id):
    from models import Batch
    batch = Batch.query.get(id)
    if batch is not None:
        db.session.delete(batch)
        db.session.commit()
    return redirect('/batches')


# ---------------- BATCH SUBJECT CONFIG ----------------
@app.route('/assign_batch_subject', methods=['POST'])
def assign_batch_subject():
    from models import BatchSubject

    db.session.add(BatchSubject(
        batch_id=request.form['batch_id'],
        subject_id=request.form['subject_id'],
        is_double=True if request.form.get('is_double') else False,
        lectures_required=int(request.form.get('lectures', 0))
    ))
    db.session.commit()

    flash("✅ Subject assigned to batch", "success")
    return redirect('/batches')


# ---------------- TIMETABLE VIEW ----------------
@app.route('/timetable_view')
def timetable_view():
    from models import Timetable, TimeSlot, Batch

    batch_id = request.args.get('batch_id')

    query = Timetable.query
    if batch_id:
        query = query.filter_by(batch_id=batch_id)

    return render_template(
        'admin/timetable_view.html',
        timetable=query.all(),
        slots=TimeSlot.query.all(),
        days=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
        batches=Batch.query.all(),
        selected_batch=batch_id
    )

#---------------- UPDATE TIMETABLE ENTRY (AJAX) ----------------
@app.route('/update_timetable', methods=['POST'])
def update_timetable():
    from models import Timetable

    data = request.json

    entry = Timetable.query.get(data['id'])

    entry.day = data['day']
    entry.timeslot_id = data['slot']

    # 🔥 Re-check conflict
    conflict = (
        Timetable.query.filter(
            Timetable.id != entry.id,
            Timetable.day == entry.day,
            Timetable.timeslot_id == entry.timeslot_id,
            (
                (Timetable.teacher_id == entry.teacher_id) |
                (Timetable.room_id == entry.room_id)
            )
        ).first()
    )

    entry.is_conflict = True if conflict else False

    db.session.commit()

    return {"status": "updated"}


#---------------- ADD ROOM ----------------
@app.route('/add_room', methods=['POST'])
def add_room():
    from models import Room

    if Room.query.filter_by(name=request.form['name']).first():
        flash("Room already exists", "danger")
        return redirect('/rooms')

    db.session.add(Room(
        name=request.form['name'],
        type=request.form['type'],
        capacity=int(request.form['capacity'])
    ))
    db.session.commit()
    return redirect('/rooms')

#---------------- EDIT ROOM ----------------
@app.route('/edit_room/<int:id>', methods=['POST'])
def edit_room(id):
    from models import Room

    room = Room.query.get(id)

    room.name = request.form['name']
    room.type = request.form['type']
    room.capacity = int(request.form['capacity'])

    db.session.commit()
    return redirect('/rooms')


# ---------------- AUTO GENERATE ----------------
@app.route('/auto_generate')
def auto_generate():
    from models import Timetable, Batch, Teacher, Room, TimeSlot, BatchSubject
    import random

    Timetable.query.delete()

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    slots = TimeSlot.query.order_by(TimeSlot.slot_number).all()

    for batch in Batch.query.all():
        batch_subjects = BatchSubject.query.filter_by(batch_id=batch.id).all()
        if not batch_subjects:
            continue

        assigned_counts = {bs.id: 0 for bs in batch_subjects}
        shuffled_subjects = list(batch_subjects)
        random.shuffle(shuffled_subjects)

        for day in days:
            slot_index = 0
            while slot_index < len(slots):
                placed = False

                for batch_subject in shuffled_subjects:
                    subject = batch_subject.subject
                    if not subject:
                        continue

                    if batch_subject.lectures_required > 0 and assigned_counts[batch_subject.id] >= batch_subject.lectures_required:
                        continue

                    if subject.teacher_id:
                        teacher = Teacher.query.get(subject.teacher_id)
                    else:
                        teachers = [t for t in Teacher.query.all() if subject in t.subjects]
                        if not teachers:
                            continue
                        teacher = random.choice(teachers)

                    rooms = [
                        r for r in Room.query.all()
                        if r.type == subject.room_type and r.capacity >= batch.strength
                    ]

                    if not rooms:
                        continue

                    room = random.choice(rooms)
                    block = 2 if batch_subject.is_double else 1

                    if slot_index + block > len(slots):
                        continue

                    conflicts = False
                    for offset in range(block):
                        slot = slots[slot_index + offset]
                        if (
                            Timetable.query.filter_by(day=day, timeslot_id=slot.id, teacher_id=teacher.id).first()
                            or Timetable.query.filter_by(day=day, timeslot_id=slot.id, room_id=room.id).first()
                            or Timetable.query.filter_by(day=day, timeslot_id=slot.id, batch_id=batch.id).first()
                        ):
                            conflicts = True
                            break

                    if conflicts:
                        continue

                    for offset in range(block):
                        slot = slots[slot_index + offset]
                        db.session.add(Timetable(
                            day=day,
                            timeslot_id=slot.id,
                            batch_id=batch.id,
                            subject_id=subject.id,
                            teacher_id=teacher.id,
                            room_id=room.id
                        ))

                    assigned_counts[batch_subject.id] += block
                    placed = True
                    slot_index += block
                    break

                if not placed:
                    slot_index += 1

    db.session.commit()
    flash("Timetable generated with conflict detection", "success")
    return redirect('/timetable_view')


# ---------------- EXPORT EXCEL ----------------
@app.route('/export_excel')
def export_excel():
    from models import Timetable
    from openpyxl import Workbook
    import io

    wb = Workbook()
    ws = wb.active

    ws.append(["Day", "Slot", "Batch", "Subject", "Teacher", "Room"])

    for t in Timetable.query.all():
        ws.append([
            t.day,
            t.timeslot.slot_number,
            t.batch.name,
            t.subject.name,
            t.teacher.name,
            t.room.name
        ])

    stream = io.BytesIO()
    wb.save(stream)
    stream.seek(0)

    return send_file(stream, as_attachment=True, download_name="timetable.xlsx")


# ---------------- EXPORT CALENDAR ----------------
@app.route('/export_calendar')
def export_calendar():
    from models import Timetable
    from ics import Calendar, Event

    cal = Calendar()

    for t in Timetable.query.all():
        e = Event()
        e.name = f"{t.subject.name} ({t.batch.name})"
        e.begin = f"2025-05-01 {t.timeslot.start_time}"
        e.end = f"2025-05-01 {t.timeslot.end_time}"
        cal.events.add(e)

    return str(cal)


# ---------------- HOLIDAYS ----------------
@app.route('/holidays', methods=['GET', 'POST'])
def holidays():
    from models import Holiday

    if request.method == 'POST':
        db.session.add(Holiday(
            date=request.form['date'],
            reason=request.form['reason']
        ))
        db.session.commit()

    return render_template('admin/holidays.html', holidays=Holiday.query.all())

#---------------- ADD TIMETABLE ENTRY ----------------
@app.route('/add_timetable', methods=['POST'])
def add_timetable():
    from models import Timetable, Teacher, BatchSubject

    day = request.form['day']
    slot_id = int(request.form['timeslot_id'])
    batch_id = int(request.form['batch_id'])
    subject_id = int(request.form['subject_id'])
    teacher_id = int(request.form['teacher_id'])
    room_id = int(request.form['room_id'])

    # ✅ Validate subject assigned to batch
    bs = BatchSubject.query.filter_by(
        batch_id=batch_id,
        subject_id=subject_id
    ).first()

    if not bs:
        flash("❌ Subject not assigned to this batch!", "danger")
        return redirect('/timetable')

    # ✅ Validate teacher teaches subject
    teacher = Teacher.query.get(teacher_id)
    if subject_id not in [s.id for s in teacher.subjects]:
        flash("❌ Teacher not assigned to this subject!", "danger")
        return redirect('/timetable')

    # ❌ Clash checks
    if Timetable.query.filter_by(day=day, timeslot_id=slot_id, teacher_id=teacher_id).first():
        flash("❌ Teacher already booked!", "danger")
        return redirect('/timetable')

    if Timetable.query.filter_by(day=day, timeslot_id=slot_id, batch_id=batch_id).first():
        flash("❌ Batch already has class!", "danger")
        return redirect('/timetable')

    if Timetable.query.filter_by(day=day, timeslot_id=slot_id, room_id=room_id).first():
        flash("❌ Room already booked!", "danger")
        return redirect('/timetable')

    # ✅ Handle double class
    block = 2 if bs.is_double else 1

    from models import TimeSlot
    slots = TimeSlot.query.order_by(TimeSlot.slot_number).all()

    current_index = next((i for i, s in enumerate(slots) if s.id == slot_id), None)

    for i in range(block):
        if current_index + i >= len(slots):
            break

        s = slots[current_index + i]

        # double class clash check
        if Timetable.query.filter_by(day=day, timeslot_id=s.id, teacher_id=teacher_id).first():
            continue

        db.session.add(Timetable(
            day=day,
            timeslot_id=s.id,
            batch_id=batch_id,
            subject_id=subject_id,
            teacher_id=teacher_id,
            room_id=room_id
        ))

    db.session.commit()

    flash("✅ Timetable entry added!", "success")
    return redirect('/timetable')

#---------------- TIMETABLE CONFIG ----------------
@app.route('/timetable')
def timetable():
    from models import Timetable, Batch, Subject, Teacher, Room, TimeSlot, BatchSubject

    return render_template(
        'admin/timetable.html',
        timetable=Timetable.query.all(),
        batches=Batch.query.all(),
        subjects=Subject.query.all(),
        teachers=Teacher.query.all(),
        rooms=Room.query.all(),
        slots=TimeSlot.query.all(),
        batch_subjects=BatchSubject.query.all()
    )


#--------------------------------- EXPORT PDF (Improved) ----------------------------------------
@app.route('/export_pdf')
def export_pdf():
    from models import Timetable, TimeSlot, Batch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.lib.styles import getSampleStyleSheet
    import io

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        leftMargin=10,
        rightMargin=10,
        topMargin=8,
        bottomMargin=8,
    )

    styles = getSampleStyleSheet()
    title_style = styles["Title"]
    title_style.fontSize = 12
    title_style.leading = 14

    cell_style = styles["Normal"]
    cell_style.fontSize = 7
    cell_style.leading = 8

    # ✅ Color mapping
    def get_subject_color(name):
        colors_map = {
            "Math": colors.lightblue,
            "Physics": colors.lightgreen,
            "Chemistry": colors.pink,
            "English": colors.beige,
            "Computer Science": colors.lightyellow,
            "Biology": colors.lightcoral,
            "History": colors.lightcyan,
            "Geography": colors.lavender,
            "Hindi": colors.wheat,
            "BAMC Sem-1": colors.lightsteelblue,
            "BAMC Sem-2": colors.navy,
            "BAMC Sem-3": colors.whitesmoke,
            "BAMC Sem-4": colors.red,
            "BAMC Sem-5": colors.aqua,
        }
        return colors_map.get(name, colors.whitesmoke)

    # ✅ Batch filter
    batch_id = request.args.get('batch_id')

    query = Timetable.query
    batch_name = "All Batches"

    if batch_id:
        query = query.filter_by(batch_id=batch_id)
        batch = Batch.query.get(batch_id)
        if batch:
            batch_name = batch.name

    entries = query.all()

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    slots = TimeSlot.query.order_by(TimeSlot.slot_number).all()

    elements = []

    page_width, page_height = landscape(A4)
    available_width = page_width - 20 - 20
    available_height = page_height - 24 - 24
    day_width = (available_width - 95) / len(days)

    # ✅ Title
    elements.append(Paragraph(f"Class Timetable - {batch_name}", title_style))
    elements.append(Spacer(1, 6))

    # ✅ Header
    data = [["Time"] + days]

    # ✅ Build table data
    for slot in slots:
        row = [Paragraph(f"{slot.start_time} - {slot.end_time}", cell_style)]

        for day in days:
            entry = next(
                (e for e in entries if e.day == day and e.timeslot_id == slot.id),
                None
            )

            if entry:
                text = _build_pdf_cell(
                    f"{entry.subject.name}<br/>"
                    f"{entry.teacher.name}<br/>"
                    f"{entry.room.name}",
                    cell_style
                )
            else:
                text = _build_pdf_cell("", cell_style)

            row.append(text)

        data.append(row)

    # ✅ Table creation with dynamic layout
    row_height = max(28, int((available_height - 30) / len(data)))
    table = Table(
        data,
        colWidths=[95] + [day_width] * len(days),
        rowHeights=[row_height] * len(data),
        repeatRows=1
    )

    # ✅ Base styling
    table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 1, colors.black),

        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),

        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),

        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))

    # ✅ Apply subject colors
    for row_idx in range(1, len(data)):
        for col_idx in range(1, len(data[0])):
            entry = next(
                (e for e in entries
                 if e.day == days[col_idx - 1]
                 and e.timeslot_id == slots[row_idx - 1].id),
                None
            )

            if entry:
                table.setStyle([
                    ('BACKGROUND',
                     (col_idx, row_idx),
                     (col_idx, row_idx),
                     get_subject_color(entry.subject.name))
                ])

    elements.append(table)

    doc.build(elements)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"timetable_{batch_name}.pdf",
        mimetype='application/pdf'
    )
#-------------------------- EXPORT CLASSROOM PDF -------------------------------------
@app.route('/export_classroom_pdf')
def export_classroom_pdf():
    from models import Timetable, TimeSlot, Room
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.lib.styles import getSampleStyleSheet
    import io

    room_id = request.args.get('room_id')
    if not room_id:
        return "Room ID required", 400

    room = Room.query.get(room_id)
    if room is None:
        return "Room not found", 404

    entries = Timetable.query.filter_by(room_id=room_id).all()

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        leftMargin=10,
        rightMargin=10,
        topMargin=8,
        bottomMargin=8,
    )

    styles = getSampleStyleSheet()
    title_style = styles["Title"]
    title_style.fontSize = 12
    title_style.leading = 14

    cell_style = styles["Normal"]
    cell_style.fontSize = 7
    cell_style.leading = 8

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    slots = TimeSlot.query.order_by(TimeSlot.slot_number).all()
    elements = []
    page_width, page_height = landscape(A4)
    available_width = page_width - 20 - 20
    available_height = page_height - 24 - 24
    day_width = (available_width - 95) / len(days)

    elements.append(Paragraph(f"Classroom Timetable - {room.name}", title_style))
    elements.append(Spacer(1, 6))

    data = [["Time"] + days]

    for slot in slots:
        row = [Paragraph(f"{slot.start_time} - {slot.end_time}", cell_style)]
        for day in days:
            entry = next((e for e in entries if e.day == day and e.timeslot_id == slot.id), None)
            if entry:
                text = _build_pdf_cell(
                    f"{entry.subject.name}<br/>{entry.batch.name}<br/>{entry.teacher.name}",
                    cell_style
                )
            else:
                text = _build_pdf_cell("", cell_style)
            row.append(text)
        data.append(row)

    row_height = max(28, int((available_height - 30) / len(data)))
    table = Table(
        data,
        colWidths=[95] + [day_width] * len(days),
        rowHeights=[row_height] * len(data),
        repeatRows=1
    )

    table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"{room.name}_timetable.pdf",
        mimetype='application/pdf'
    )


#-------------------------- EXPORT TEACHER PDF (New) -------------------------------------
@app.route('/export_teacher_pdf')
def export_teacher_pdf():
    from models import Timetable, TimeSlot, Teacher
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.lib.styles import getSampleStyleSheet
    import io

    teacher_id = request.args.get('teacher_id')
    current_user = get_current_user()

    if not teacher_id:
        if current_user and current_user.group == 'Teacher':
            teacher_id = str(current_user.teacher_id or current_user.id)
        else:
            return "Teacher ID required", 400

    teacher = Teacher.query.get(int(teacher_id))
    if teacher is None:
        return "Teacher not found", 404

    entries = Timetable.query.filter_by(teacher_id=int(teacher_id)).all()

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        leftMargin=10,
        rightMargin=10,
        topMargin=8,
        bottomMargin=8,
    )

    styles = getSampleStyleSheet()
    title_style = styles["Title"]
    title_style.fontSize = 12
    title_style.leading = 14

    cell_style = styles["Normal"]
    cell_style.fontSize = 7
    cell_style.leading = 8

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    slots = TimeSlot.query.order_by(TimeSlot.slot_number).all()

    elements = []
    page_width, page_height = landscape(A4)
    available_width = page_width - 20 - 20
    available_height = page_height - 24 - 24
    day_width = (available_width - 95) / len(days)

    elements.append(Paragraph(f"Teacher Timetable - {teacher.name}", title_style))
    elements.append(Spacer(1, 6))

    data = [["Time"] + days]

    for slot in slots:
        row = [Paragraph(f"{slot.start_time} - {slot.end_time}", cell_style)]

        for day in days:
            entry = next(
                (e for e in entries if e.day == day and e.timeslot_id == slot.id),
                None
            )

            if entry:
                text = _build_pdf_cell(
                    f"{entry.subject.name}<br/>"
                    f"{entry.batch.name}<br/>"
                    f"{entry.room.name}",
                    cell_style
                )
            else:
                text = _build_pdf_cell("", cell_style)

            row.append(text)

        data.append(row)

    row_height = max(28, int((available_height - 30) / len(data)))
    table = Table(
        data,
        colWidths=[95] + [day_width] * len(days),
        rowHeights=[row_height] * len(data),
        repeatRows=1
    )

    table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    elements.append(table)

    doc.build(elements)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"{teacher.name}_timetable.pdf",
        mimetype='application/pdf'
    )


# ---------------- MAIN ----------------
with app.app_context():
    db.create_all()
    create_time_slots()
    ensure_default_admin()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3500, debug=True)