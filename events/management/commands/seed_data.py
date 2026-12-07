from datetime import date, timedelta

from django.core.management.base import BaseCommand

from events.models import Event, Participant


class Command(BaseCommand):
    help = 'Seed the database with 5 sample events and 10 sample participants.'

    def handle(self, *args, **options):
        today = date.today()

        sample_events = [
            {
                'event_code': 'EVT-2026-001',
                'title': 'Cloud Architecture & DevOps Summit',
                'description': (
                    'A full-day technical summit covering scalable cloud deployments, '
                    'observability, and container security best practices.'
                ),
                'venue': 'Grand Innovation Hall, Downtown Center',
                'event_date': today + timedelta(days=14),
                'capacity': 120,
                'status': Event.STATUS_UPCOMING,
            },
            {
                'event_code': 'EVT-2026-002',
                'title': 'Applied AI & Data Engineering Workshop',
                'description': (
                    'Hands-on workshop exploring modern data pipelines, evaluation '
                    'frameworks, and production machine learning workflows.'
                ),
                'venue': 'Tech Park Auditorium B',
                'event_date': today + timedelta(days=28),
                'capacity': 60,
                'status': Event.STATUS_UPCOMING,
            },
            {
                'event_code': 'EVT-2026-003',
                'title': 'Product Design & Accessibility Forum',
                'description': (
                    'Interactive sessions on calm interfaces, WCAG 2.2 compliance, '
                    'and design systems for enterprise web applications.'
                ),
                'venue': 'Harborview Conference Room 3',
                'event_date': today,
                'capacity': 45,
                'status': Event.STATUS_ONGOING,
            },
            {
                'event_code': 'EVT-2026-004',
                'title': 'Cybersecurity Essentials Symposium',
                'description': (
                    'Case studies and live demonstrations on web application security, '
                    'authentication hardening, and incident response.'
                ),
                'venue': 'Civic Science Center, Main Stage',
                'event_date': today - timedelta(days=12),
                'capacity': 80,
                'status': Event.STATUS_COMPLETED,
            },
            {
                'event_code': 'EVT-2026-005',
                'title': 'Open Source Maintainers Meetup',
                'description': (
                    'Community lightning talks and roundtable discussions on '
                    'project governance and sustainable open-source tooling.'
                ),
                'venue': 'Riverside Community Loft',
                'event_date': today + timedelta(days=7),
                'capacity': 40,
                'status': Event.STATUS_CANCELLED,
            },
        ]

        event_map = {}
        events_created = 0
        for item in sample_events:
            code = item['event_code']
            defaults = {k: v for k, v in item.items() if k != 'event_code'}
            event_obj, created = Event.objects.update_or_create(
                event_code=code,
                defaults=defaults,
            )
            event_map[code] = event_obj
            if created:
                events_created += 1

        sample_participants = [
            {
                'participant_id': 'PRT-2026-001',
                'full_name': 'Elena Rostova',
                'email': 'elena.rostova@example.com',
                'event': event_map['EVT-2026-001'],
                'attendance_status': Participant.ATTENDANCE_REGISTERED,
            },
            {
                'participant_id': 'PRT-2026-002',
                'full_name': 'Marcus Vance',
                'email': 'marcus.vance@example.com',
                'event': event_map['EVT-2026-001'],
                'attendance_status': Participant.ATTENDANCE_REGISTERED,
            },
            {
                'participant_id': 'PRT-2026-003',
                'full_name': 'Priya Nair',
                'email': 'priya.nair@example.com',
                'event': event_map['EVT-2026-001'],
                'attendance_status': Participant.ATTENDANCE_CANCELLED,
            },
            {
                'participant_id': 'PRT-2026-004',
                'full_name': 'Daniel Okafor',
                'email': 'daniel.okafor@example.com',
                'event': event_map['EVT-2026-002'],
                'attendance_status': Participant.ATTENDANCE_REGISTERED,
            },
            {
                'participant_id': 'PRT-2026-005',
                'full_name': 'Hannah Lindqvist',
                'email': 'hannah.lindqvist@example.com',
                'event': event_map['EVT-2026-002'],
                'attendance_status': Participant.ATTENDANCE_REGISTERED,
            },
            {
                'participant_id': 'PRT-2026-006',
                'full_name': 'Kenji Takahashi',
                'email': 'kenji.takahashi@example.com',
                'event': event_map['EVT-2026-003'],
                'attendance_status': Participant.ATTENDANCE_ATTENDED,
            },
            {
                'participant_id': 'PRT-2026-007',
                'full_name': 'Sofia Mendoza',
                'email': 'sofia.mendoza@example.com',
                'event': event_map['EVT-2026-003'],
                'attendance_status': Participant.ATTENDANCE_ATTENDED,
            },
            {
                'participant_id': 'PRT-2026-008',
                'full_name': 'Liam Gallagher',
                'email': 'liam.gallagher@example.com',
                'event': event_map['EVT-2026-004'],
                'attendance_status': Participant.ATTENDANCE_ATTENDED,
            },
            {
                'participant_id': 'PRT-2026-009',
                'full_name': 'Amina Al-Mansoor',
                'email': 'amina.almansoor@example.com',
                'event': event_map['EVT-2026-004'],
                'attendance_status': Participant.ATTENDANCE_ATTENDED,
            },
            {
                'participant_id': 'PRT-2026-010',
                'full_name': 'Noah Bennett',
                'email': 'noah.bennett@example.com',
                'event': event_map['EVT-2026-005'],
                'attendance_status': Participant.ATTENDANCE_CANCELLED,
            },
        ]

        participants_created = 0
        for item in sample_participants:
            pid = item['participant_id']
            defaults = {k: v for k, v in item.items() if k != 'participant_id'}
            _, created = Participant.objects.update_or_create(
                participant_id=pid,
                defaults=defaults,
            )
            if created:
                participants_created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seed complete: {events_created} new event(s) '
                f'({Event.objects.count()} total), '
                f'{participants_created} new participant(s) '
                f'({Participant.objects.count()} total).'
            )
        )
