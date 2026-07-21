import unittest

import app as app_module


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

    def test_auto_generate_respects_double_class_blocks(self):
        with self.app.app_context():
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

            response = self.client.get('/auto_generate', follow_redirects=True)
            self.assertEqual(response.status_code, 200)

            entries = app_module.models.Timetable.query.filter_by(batch_id=batch.id, subject_id=subject.id).all()
            self.assertTrue(entries)
            self.assertTrue(any(
                e1.timeslot_id + 1 == e2.timeslot_id
                for e1 in entries
                for e2 in entries
                if e1.day == e2.day and e1.id != e2.id
            ))


if __name__ == '__main__':
    unittest.main()
