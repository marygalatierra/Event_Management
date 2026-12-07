from django.contrib import admin

from .models import Event, Participant


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        'event_code',
        'title',
        'venue',
        'event_date',
        'capacity',
        'status',
        'created_at',
    )
    list_filter = ('status', 'event_date')
    search_fields = ('event_code', 'title', 'venue')
    ordering = ('event_date', 'title')


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = (
        'participant_id',
        'full_name',
        'email',
        'event',
        'attendance_status',
        'registered_at',
    )
    list_filter = ('attendance_status', 'event')
    search_fields = ('participant_id', 'full_name', 'email')
    ordering = ('-registered_at',)
