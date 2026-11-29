from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import MigraineLogForm
from .models import MigraineLog, Symptom, Trigger

User = get_user_model()


class MigraineLoggerTests(TestCase):
    def setUp(self):
        self.patient_a = User.objects.create_user(
            username='patient_a',
            email='patient_a@example.com',
            password='StrongPassword123!',
            role='patient',
        )
        self.patient_b = User.objects.create_user(
            username='patient_b',
            email='patient_b@example.com',
            password='StrongPassword123!',
            role='patient',
        )
        self.doctor = User.objects.create_user(
            username='doctor_one',
            email='doctor_one@example.com',
            password='StrongPassword123!',
            role='doctor',
        )

        self.aura = Symptom.objects.create(name='Visual Aura')
        self.nausea = Symptom.objects.create(name='Nausea')
        self.stress = Trigger.objects.create(name='High Stress')

        now = timezone.now()
        self.shared_log = MigraineLog.objects.create(
            patient=self.patient_a,
            start_time=now - timedelta(hours=5),
            end_time=now - timedelta(hours=3),
            severity_score=7,
            medication_taken='Ibuprofen 400mg',
            notes='Throbbing left temple',
            is_shared_with_doctor=True,
        )
        self.shared_log.symptoms.add(self.aura)
        self.shared_log.triggers.add(self.stress)

        self.private_log = MigraineLog.objects.create(
            patient=self.patient_a,
            start_time=now - timedelta(days=2),
            end_time=now - timedelta(days=2) + timedelta(hours=2),
            severity_score=4,
            medication_taken='Rest',
            notes='Private episode',
            is_shared_with_doctor=False,
        )

        self.patient_b_log = MigraineLog.objects.create(
            patient=self.patient_b,
            start_time=now - timedelta(hours=8),
            end_time=now - timedelta(hours=6),
            severity_score=6,
            medication_taken='Sumatriptan',
            notes='Patient B log',
            is_shared_with_doctor=True,
        )

    def _valid_payload(self, **overrides):
        now = timezone.now()
        payload = {
            'start_time': (now - timedelta(hours=4)).strftime('%Y-%m-%dT%H:%M'),
            'end_time': (now - timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M'),
            'severity_score': 8,
            'symptoms': [self.aura.pk, self.nausea.pk],
            'triggers': [self.stress.pk],
            'medication_taken': '  Sumatriptan 50mg  ',
            'notes': '  Started after screen time  ',
            'is_shared_with_doctor': True,
        }
        payload.update(overrides)
        return payload

    # 1. Valid input (create + form cleaning)
    def test_create_migraine_log_with_valid_input(self):
        self.client.force_login(self.patient_a)
        url = reverse('migraine_create')
        response = self.client.post(url, data=self._valid_payload())

        self.assertRedirects(response, reverse('migraine_list'))
        created = MigraineLog.objects.exclude(
            pk__in=[self.shared_log.pk, self.private_log.pk, self.patient_b_log.pk]
        ).first()
        self.assertIsNotNone(created)
        self.assertEqual(created.patient, self.patient_a)
        self.assertEqual(created.severity_score, 8)
        self.assertEqual(created.medication_taken, 'Sumatriptan 50mg')
        self.assertEqual(created.notes, 'Started after screen time')
        self.assertEqual(set(created.symptoms.values_list('pk', flat=True)), {self.aura.pk, self.nausea.pk})

    # 2. Valid input (edit existing log)
    def test_update_own_migraine_log_with_valid_input(self):
        self.client.force_login(self.patient_a)
        url = reverse('migraine_update', kwargs={'pk': self.shared_log.pk})
        response = self.client.post(
            url,
            data=self._valid_payload(severity_score=9, notes='Worse in bright light'),
        )

        self.assertRedirects(response, reverse('migraine_list'))
        self.shared_log.refresh_from_db()
        self.assertEqual(self.shared_log.severity_score, 9)
        self.assertEqual(self.shared_log.notes, 'Worse in bright light')

    # 3. Invalid input: future start_time rejected
    def test_reject_future_start_time(self):
        self.client.force_login(self.patient_a)
        initial_count = MigraineLog.objects.count()
        future_start = (timezone.now() + timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M')

        response = self.client.post(
            reverse('migraine_create'),
            data=self._valid_payload(start_time=future_start, end_time=''),
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(MigraineLog.objects.count(), initial_count)
        self.assertIn('start_time', response.context['form'].errors)

    # 4. Invalid input: end_time earlier than start_time rejected
    def test_reject_end_time_before_start_time(self):
        now = timezone.now()
        form = MigraineLogForm(
            data={
                'start_time': (now - timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M'),
                'end_time': (now - timedelta(hours=4)).strftime('%Y-%m-%dT%H:%M'),
                'severity_score': 5,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn('end_time', form.errors)

    # 5. Invalid input: severity_score out of 1-10 range rejected
    def test_reject_out_of_range_severity_score(self):
        self.client.force_login(self.patient_a)
        initial_count = MigraineLog.objects.count()

        response_high = self.client.post(
            reverse('migraine_create'),
            data=self._valid_payload(severity_score=11),
        )
        response_low = self.client.post(
            reverse('migraine_create'),
            data=self._valid_payload(severity_score=0),
        )

        self.assertEqual(response_high.status_code, 200)
        self.assertEqual(response_low.status_code, 200)
        self.assertEqual(MigraineLog.objects.count(), initial_count)
        self.assertIn('severity_score', response_high.context['form'].errors)
        self.assertIn('severity_score', response_low.context['form'].errors)

    # 6. Authentication required on core views
    def test_anonymous_user_redirected_to_login(self):
        protected_urls = [
            reverse('migraine_list'),
            reverse('migraine_create'),
            reverse('migraine_update', kwargs={'pk': self.shared_log.pk}),
            reverse('migraine_delete', kwargs={'pk': self.shared_log.pk}),
            reverse('doctor_shared_logs'),
        ]
        for url in protected_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn(reverse('login'), response.url)

    # 7. Ownership / IDOR protection: another patient gets 404 on edit & delete
    def test_other_patient_cannot_edit_or_delete_another_patients_log(self):
        self.client.force_login(self.patient_b)

        edit_response = self.client.get(
            reverse('migraine_update', kwargs={'pk': self.shared_log.pk})
        )
        delete_response = self.client.post(
            reverse('migraine_delete', kwargs={'pk': self.shared_log.pk})
        )

        self.assertEqual(edit_response.status_code, 404)
        self.assertEqual(delete_response.status_code, 404)
        self.assertTrue(MigraineLog.objects.filter(pk=self.shared_log.pk).exists())

    # 8. Patient list isolation: patient B only sees their own logs
    def test_patient_list_only_shows_own_logs(self):
        self.client.force_login(self.patient_b)
        response = self.client.get(reverse('migraine_list'))

        self.assertEqual(response.status_code, 200)
        logs_in_context = list(response.context['logs'])
        self.assertEqual(logs_in_context, [self.patient_b_log])

    # 9. Role-based access control: doctor blocked from patient-only create view (403)
    def test_doctor_forbidden_from_patient_create_view(self):
        self.client.force_login(self.doctor)
        response = self.client.get(reverse('migraine_create'))
        self.assertEqual(response.status_code, 403)

    # 10. Doctor view & POST-only delete behavior
    def test_doctor_sees_only_shared_logs_and_delete_requires_post(self):
        self.client.force_login(self.doctor)
        doc_response = self.client.get(reverse('doctor_shared_logs'))
        self.assertEqual(doc_response.status_code, 200)
        shared_ids = set(doc_response.context['logs'].values_list('pk', flat=True))
        self.assertIn(self.shared_log.pk, shared_ids)
        self.assertIn(self.patient_b_log.pk, shared_ids)
        self.assertNotIn(self.private_log.pk, shared_ids)

        self.client.force_login(self.patient_a)
        delete_url = reverse('migraine_delete', kwargs={'pk': self.private_log.pk})
        get_resp = self.client.get(delete_url)
        self.assertEqual(get_resp.status_code, 200)
        self.assertTrue(MigraineLog.objects.filter(pk=self.private_log.pk).exists())

        post_resp = self.client.post(delete_url)
        self.assertRedirects(post_resp, reverse('migraine_list'))
        self.assertFalse(MigraineLog.objects.filter(pk=self.private_log.pk).exists())