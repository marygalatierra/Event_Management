import base64
import json
from datetime import date, timedelta
from io import StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Event, Participant


class EventManagementTests(TestCase):
    def setUp(self):
        self.username = 'admin_tester'
        self.password = 'SecurePass123!'
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
        )
        self.event = Event.objects.create(
            event_code='EVT-100',
            title='Django Conf Local',
            description='Annual community gathering.',
            venue='Main Convention Hall',
            event_date=date.today() + timedelta(days=10),
            capacity=2,
            status=Event.STATUS_UPCOMING,
        )
        self.participant = Participant.objects.create(
            participant_id='PRT-100',
            full_name='Jane Doe',
            email='jane@example.com',
            event=self.event,
            attendance_status=Participant.ATTENDANCE_ATTENDED,
        )

    def _basic_auth_header(self, username=None, password=None):
        user = username if username is not None else self.username
        pwd = password if password is not None else self.password
        token = base64.b64encode(f'{user}:{pwd}'.encode('utf-8')).decode('ascii')
        return f'Basic {token}'

    def test_unauthenticated_redirects_to_login(self):
        protected_urls = [
            reverse('home'),
            reverse('dashboard'),
            reverse('event_list'),
            reverse('event_create'),
            reverse('participant_list'),
            reverse('participant_create'),
        ]
        for url in protected_urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302)
            self.assertIn(reverse('login'), resp.url)

    def test_login_page_and_navbar_testing_hooks(self):
        login_resp = self.client.get(reverse('login'))
        self.assertEqual(login_resp.status_code, 200)
        self.assertContains(login_resp, 'id="id_username"')
        self.assertContains(login_resp, 'id="id_password"')
        self.assertContains(login_resp, 'id="btn-login"')

        self.client.login(username=self.username, password=self.password)
        dash_resp = self.client.get(reverse('dashboard'))
        self.assertEqual(dash_resp.status_code, 200)
        for hook in [
            'id="nav-dashboard"',
            'id="nav-events"',
            'id="nav-add-event"',
            'id="nav-participants"',
            'id="nav-logout"',
            f'Welcome, {self.username}',
        ]:
            self.assertContains(dash_resp, hook)

    def test_event_crud_and_validation(self):
        self.client.login(username=self.username, password=self.password)

        # List page hooks
        list_resp = self.client.get(reverse('event_list'))
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, 'id="live-search-input"')
        self.assertContains(list_resp, 'btn-edit-event')
        self.assertContains(list_resp, 'btn-delete-event')

        # Create form hooks
        create_get = self.client.get(reverse('event_create'))
        for hook in [
            'id="id_event_code"',
            'id="id_title"',
            'id="id_description"',
            'id="id_venue"',
            'id="id_event_date"',
            'id="id_capacity"',
            'id="id_status"',
            'id="btn-save-event"',
        ]:
            self.assertContains(create_get, hook)

        # Duplicate event code rejected
        dup_resp = self.client.post(
            reverse('event_create'),
            {
                'event_code': 'EVT-100',
                'title': 'Duplicate Event',
                'description': '',
                'venue': 'Room 1',
                'event_date': '2026-12-20',
                'capacity': 10,
                'status': 'Upcoming',
            },
        )
        self.assertEqual(dup_resp.status_code, 200)
        self.assertEqual(Event.objects.count(), 1)

        # Zero capacity rejected
        cap_resp = self.client.post(
            reverse('event_create'),
            {
                'event_code': 'EVT-101',
                'title': 'Zero Capacity',
                'description': '',
                'venue': 'Room 2',
                'event_date': '2026-12-20',
                'capacity': 0,
                'status': 'Upcoming',
            },
        )
        self.assertEqual(cap_resp.status_code, 200)
        self.assertEqual(Event.objects.count(), 1)

        # Valid create
        ok_resp = self.client.post(
            reverse('event_create'),
            {
                'event_code': 'EVT-101',
                'title': 'Spring Workshop',
                'description': 'Hands-on session',
                'venue': 'Lab 4',
                'event_date': '2026-12-25',
                'capacity': 30,
                'status': 'Upcoming',
            },
            follow=True,
        )
        self.assertEqual(ok_resp.status_code, 200)
        new_event = Event.objects.get(event_code='EVT-101')
        self.assertEqual(new_event.title, 'Spring Workshop')

        # Update
        edit_resp = self.client.post(
            reverse('event_update', args=[new_event.pk]),
            {
                'event_code': 'EVT-101',
                'title': 'Spring Workshop Updated',
                'description': 'Updated desc',
                'venue': 'Lab 5',
                'event_date': '2026-12-26',
                'capacity': 40,
                'status': 'Ongoing',
            },
            follow=True,
        )
        self.assertEqual(edit_resp.status_code, 200)
        new_event.refresh_from_db()
        self.assertEqual(new_event.title, 'Spring Workshop Updated')
        self.assertEqual(new_event.status, 'Ongoing')

        # Delete confirm page hook + POST delete
        del_get = self.client.get(reverse('event_delete', args=[new_event.pk]))
        self.assertContains(del_get, 'id="btn-confirm-delete"')

        del_post = self.client.post(
            reverse('event_delete', args=[new_event.pk]),
            follow=True,
        )
        self.assertEqual(del_post.status_code, 200)
        self.assertFalse(Event.objects.filter(pk=new_event.pk).exists())

    def test_participant_crud_and_capacity_check(self):
        self.client.login(username=self.username, password=self.password)

        form_get = self.client.get(reverse('participant_create'))
        for hook in [
            'id="id_participant_id"',
            'id="id_full_name"',
            'id="id_email"',
            'id="id_event"',
            'id="id_attendance_status"',
            'id="btn-save-participant"',
        ]:
            self.assertContains(form_get, hook)

        # Register second participant (capacity is 2, currently 1)
        resp = self.client.post(
            reverse('participant_create'),
            {
                'participant_id': 'PRT-101',
                'full_name': 'John Smith',
                'email': 'john@example.com',
                'event': self.event.pk,
                'attendance_status': 'Registered',
            },
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Participant.objects.count(), 2)

        # Third active participant exceeds capacity=2 -> rejected
        over_resp = self.client.post(
            reverse('participant_create'),
            {
                'participant_id': 'PRT-102',
                'full_name': 'Extra Person',
                'email': 'extra@example.com',
                'event': self.event.pk,
                'attendance_status': 'Registered',
            },
        )
        self.assertEqual(over_resp.status_code, 200)
        self.assertEqual(Participant.objects.count(), 2)

        # Delete participant
        p = Participant.objects.get(participant_id='PRT-101')
        del_resp = self.client.post(reverse('participant_delete', args=[p.pk]), follow=True)
        self.assertEqual(del_resp.status_code, 200)
        self.assertEqual(Participant.objects.count(), 1)

    def test_api_events_auth_get_and_post(self):
        api_url = reverse('api_events')

        # Unauthenticated GET & POST -> 401
        self.assertEqual(self.client.get(api_url).status_code, 401)
        self.assertEqual(
            self.client.post(api_url, data='{}', content_type='application/json').status_code,
            401,
        )

        # Basic Auth GET with ?q= filter
        get_resp = self.client.get(
            f'{api_url}?q=Convention',
            HTTP_AUTHORIZATION=self._basic_auth_header(),
        )
        self.assertEqual(get_resp.status_code, 200)
        items = get_resp.json()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]['event_code'], 'EVT-100')
        self.assertEqual(items[0]['participant_count'], 1)

        # Basic Auth POST valid -> 201 Created
        payload = {
            'event_code': 'EVT-API-001',
            'title': 'API Created Summit',
            'venue': 'Cloud Hall',
            'event_date': '2026-12-30',
            'capacity': 75,
            'status': 'Upcoming',
        }
        post_resp = self.client.post(
            api_url,
            data=json.dumps(payload),
            content_type='application/json',
            HTTP_AUTHORIZATION=self._basic_auth_header(),
        )
        self.assertEqual(post_resp.status_code, 201)
        created = post_resp.json()
        self.assertEqual(created['event_code'], 'EVT-API-001')
        self.assertEqual(created['participant_count'], 0)

        # Basic Auth POST invalid -> 400 Bad Request
        bad_resp = self.client.post(
            api_url,
            data=json.dumps({'event_code': 'EVT-API-001', 'title': '', 'capacity': -5}),
            content_type='application/json',
            HTTP_AUTHORIZATION=self._basic_auth_header(),
        )
        self.assertEqual(bad_resp.status_code, 400)
        self.assertIn('errors', bad_resp.json())

        # Session Auth GET works for browser Fetch API
        self.client.login(username=self.username, password=self.password)
        session_resp = self.client.get(api_url)
        self.assertEqual(session_resp.status_code, 200)
        self.assertEqual(len(session_resp.json()), 2)

    def test_seed_data_command(self):
        Event.objects.all().delete()
        out = StringIO()
        call_command('seed_data', stdout=out)
        self.assertEqual(Event.objects.count(), 5)
        self.assertEqual(Participant.objects.count(), 10)

        # Running again is idempotent
        call_command('seed_data', stdout=out)
        self.assertEqual(Event.objects.count(), 5)
        self.assertEqual(Participant.objects.count(), 10)
