import unittest

import app as app_module
from werkzeug.security import generate_password_hash


class AppRouteTests(unittest.TestCase):
    def setUp(self):
        self.app = app_module.app
        self.app.config.update(TESTING=True)
        self.client = self.app.test_client()
        with self.app.app_context():
            app_module.db.drop_all()
            app_module.db.create_all()

    def test_delete_missing_subject_redirects_instead_of_error(self):
        response = self.client.get('/delete_subject/999999', follow_redirects=False)
        self.assertEqual(response.status_code, 302)

    def test_home_page_is_public(self):
        response = self.client.get('/', follow_redirects=False)
        self.assertEqual(response.status_code, 200)

    def test_protected_routes_redirect_to_login(self):
        response = self.client.get('/subjects', follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.location)

    def test_admin_can_create_teacher_user(self):
        with self.app.app_context():
            admin = app_module.models.User(username='admin', password_hash=generate_password_hash('admin123'), group='Admin')
            app_module.db.session.add(admin)
            app_module.db.session.commit()

        self.client.post('/login', data={'username': 'admin', 'password': 'admin123'})
        response = self.client.post('/users', data={'username': 'teacher1', 'password': 'teacher123', 'group': 'Teacher'}, follow_redirects=False)

        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            user = app_module.models.User.query.filter_by(username='teacher1').first()
            self.assertIsNotNone(user)
            self.assertEqual(user.group, 'Teacher')

    def test_teacher_can_access_their_timetable(self):
        with self.app.app_context():
            teacher = app_module.models.User(username='teacher', password_hash=generate_password_hash('teacher123'), group='Teacher')
            app_module.db.session.add(teacher)
            app_module.db.session.commit()

            slot = app_module.models.TimeSlot(slot_number=1, start_time='09:00', end_time='10:00')
            batch = app_module.models.Batch(name='Batch A', strength=20)
            subject = app_module.models.Subject(name='Math', total_lectures=2, is_double=False, room_type='Classroom')
            room = app_module.models.Room(name='R1', type='Classroom', capacity=20)
            app_module.db.session.add_all([slot, batch, subject, room])
            app_module.db.session.commit()

            app_module.db.session.add(app_module.models.Timetable(
                day='Monday',
                timeslot_id=slot.id,
                batch_id=batch.id,
                subject_id=subject.id,
                teacher_id=1,
                room_id=room.id,
            ))
            app_module.db.session.commit()

        self.client.post('/login', data={'username': 'teacher', 'password': 'teacher123'})
        response = self.client.get('/my_timetable', follow_redirects=False)
        self.assertEqual(response.status_code, 200)

    def test_auto_generate_respects_double_class_blocks(self):
        with self.app.app_context():
            app_module.db.session.add(app_module.models.User(
                username='admin',
                password_hash=generate_password_hash('admin123'),
                group='Admin'
            ))
            app_module.create_time_slots()

            teacher = app_module.models.Teacher(name='Test Teacher', email='teacher@example.com')
            room = app_module.models.Room(name='R1', type='Classroom', capacity=30)
            batch = app_module.models.Batch(name='Batch A', strength=20)
            subject = app_module.models.Subject(
                name='Math',
                total_lectures=2,
                is_double=False,
                room_type='Classroom',
                teacher_id=None
            )
            app_module.db.session.add_all([teacher, room, batch, subject])
            app_module.db.session.commit()

            subject.teacher_id = teacher.id
            app_module.db.session.add(app_module.models.BatchSubject(
                batch_id=batch.id,
                subject_id=subject.id,
                is_double=True,
                lectures_required=2
            ))
            app_module.db.session.commit()
            batch_id = batch.id
            subject_id = subject.id

        self.client.post('/login', data={'username': 'admin', 'password': 'admin123'})
        response = self.client.get('/auto_generate', follow_redirects=True)
        self.assertEqual(response.status_code, 200)

        with self.app.app_context():
            entries = app_module.models.Timetable.query.filter_by(batch_id=batch_id, subject_id=subject_id).all()
            self.assertTrue(entries)
            self.assertTrue(any(
                e1.timeslot_id + 1 == e2.timeslot_id
                for e1 in entries
                for e2 in entries
                if e1.day == e2.day and e1.id != e2.id
            ))


if __name__ == '__main__':
    unittest.main()
