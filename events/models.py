from django.db import models


class Event(models.Model):
    STATUS_UPCOMING = 'Upcoming'
    STATUS_ONGOING = 'Ongoing'
    STATUS_COMPLETED = 'Completed'
    STATUS_CANCELLED = 'Cancelled'

    STATUS_CHOICES = [
        (STATUS_UPCOMING, 'Upcoming'),
        (STATUS_ONGOING, 'Ongoing'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    event_code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    venue = models.CharField(max_length=150)
    event_date = models.DateField()
    capacity = models.PositiveIntegerField(default=50)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_UPCOMING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['event_date', 'title']

    def __str__(self):
        return f'{self.event_code} - {self.title}'

    @property
    def participant_count(self):
        if hasattr(self, 'annotated_participant_count'):
            return self.annotated_participant_count
        return self.participants.count()

    @property
    def badge_class(self):
        return {
            self.STATUS_UPCOMING: 'badge-upcoming',
            self.STATUS_ONGOING: 'badge-ongoing',
            self.STATUS_COMPLETED: 'badge-completed',
            self.STATUS_CANCELLED: 'badge-cancelled',
        }.get(self.status, 'badge-completed')


class Participant(models.Model):
    ATTENDANCE_REGISTERED = 'Registered'
    ATTENDANCE_ATTENDED = 'Attended'
    ATTENDANCE_CANCELLED = 'Cancelled'

    ATTENDANCE_CHOICES = [
        (ATTENDANCE_REGISTERED, 'Registered'),
        (ATTENDANCE_ATTENDED, 'Attended'),
        (ATTENDANCE_CANCELLED, 'Cancelled'),
    ]

    participant_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='participants',
    )
    attendance_status = models.CharField(
        max_length=20,
        choices=ATTENDANCE_CHOICES,
        default=ATTENDANCE_REGISTERED,
    )
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-registered_at', 'full_name']

    def __str__(self):
        return f'{self.participant_id} - {self.full_name}'

    @property
    def badge_class(self):
        return {
            self.ATTENDANCE_REGISTERED: 'badge-upcoming',
            self.ATTENDANCE_ATTENDED: 'badge-ongoing',
            self.ATTENDANCE_CANCELLED: 'badge-cancelled',
        }.get(self.attendance_status, 'badge-completed')
