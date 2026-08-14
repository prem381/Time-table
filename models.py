from extensions import db

# ------------------ Teacher-Subject Association ------------------
teacher_subject = db.Table(
    'teacher_subject',
    db.Column('teacher_id', db.Integer, db.ForeignKey('teacher.id')),
    db.Column('subject_id', db.Integer, db.ForeignKey('subject.id'))
)

# ------------------ Batch-Subject Association (ADVANCED) ------------------
class BatchSubject(db.Model):
    __tablename__ = 'batch_subject'

    id = db.Column(db.Integer, primary_key=True)

    batch_id = db.Column(db.Integer, db.ForeignKey('batch.id'))
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'))

    # 🔥 CONTROL FEATURES
    is_double = db.Column(db.Boolean, default=False)
    lectures_required = db.Column(db.Integer, default=0)

    # Relationships
    subject = db.relationship("Subject", backref="batch_links")


# ------------------ SUBJECT ------------------
class Subject(db.Model):
    __tablename__ = 'subject'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    # Default lecture count (used if batch-specific not set)
    total_lectures = db.Column(db.Integer, nullable=False)

    # (Optional global fallback)
    is_double = db.Column(db.Boolean, default=False)

    # ✅ NEW: required room type
    room_type = db.Column(db.String(50))  # Lab / Classroom / Studio / PRT Room

    # ✅ NEW: fixed teacher for semester
    teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'), nullable=True)
    teacher = db.relationship('Teacher', backref='fixed_subjects')

    def __repr__(self):
        return f"<Subject {self.name}>"


# ------------------ USER ------------------
class User(db.Model):
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    group = db.Column(db.String(20), nullable=False, default='Student')
    teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'), nullable=True)

    def __repr__(self):
        return f"<User {self.username}>"


# ------------------ TEACHER ------------------
class Teacher(db.Model):
    __tablename__ = 'teacher'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))

    # Many-to-Many
    subjects = db.relationship(
        'Subject',
        secondary=teacher_subject,
        backref='teachers'
    )
    def __repr__(self):
        return f"<Teacher {self.name}>"


# ------------------ BATCH --------------------------------
class Batch(db.Model):
    __tablename__ = 'batch'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    strength = db.Column(db.Integer)

    # 🔥 Use BatchSubject instead of direct many-to-many
    subjects = db.relationship(
        'BatchSubject',
        backref='batch',
        cascade="all, delete"
    )

    def __repr__(self):
        return f"<Batch {self.name}>"


# ------------------ ROOM ------------------
class Room(db.Model):
    __tablename__ = 'room'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    type = db.Column(db.String(50))  # Lab / Classroom / Studio / PRT Room
    capacity = db.Column(db.Integer)

    def __repr__(self):
        return f"<Room {self.name}>"


# ------------------ TIMESLOT ------------------
class TimeSlot(db.Model):
    __tablename__ = 'timeslot'

    id = db.Column(db.Integer, primary_key=True)
    slot_number = db.Column(db.Integer)
    start_time = db.Column(db.String(10))
    end_time = db.Column(db.String(10))

    def __repr__(self):
        return f"<Slot {self.slot_number}>"


# ------------------ TIMETABLE ------------------
class Timetable(db.Model):
    __tablename__ = 'timetable'

    id = db.Column(db.Integer, primary_key=True)

    day = db.Column(db.String(20))

    timeslot_id = db.Column(db.Integer, db.ForeignKey('timeslot.id'))
    batch_id = db.Column(db.Integer, db.ForeignKey('batch.id'))
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'))
    teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'))
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'))

    # 🔥 Cancellation support
    is_cancelled = db.Column(db.Boolean, default=False)

    # Relationships
    timeslot = db.relationship('TimeSlot')
    batch = db.relationship('Batch')
    subject = db.relationship('Subject')
    teacher = db.relationship('Teacher')
    room = db.relationship('Room')

    def __repr__(self):
        return f"<Timetable {self.day} Slot-{self.timeslot_id}>"


# ------------------ HOLIDAY ------------------
class Holiday(db.Model):
    __tablename__ = 'holiday'

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String(20))
    reason = db.Column(db.String(200))

    def __repr__(self):
        return f"<Holiday {self.date}>"