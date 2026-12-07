from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Event, Participant


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                'id': 'id_username',
                'class': 'form-control',
                'placeholder': 'Enter your username',
                'autocomplete': 'username',
                'autofocus': True,
            }
        )
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                'id': 'id_password',
                'class': 'form-control',
                'placeholder': 'Enter your password',
                'autocomplete': 'current-password',
            }
        )
    )


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            'event_code',
            'title',
            'description',
            'venue',
            'event_date',
            'capacity',
            'status',
        ]
        widgets = {
            'event_code': forms.TextInput(
                attrs={
                    'id': 'id_event_code',
                    'class': 'form-control',
                    'placeholder': 'e.g. EVT-2026-001',
                }
            ),
            'title': forms.TextInput(
                attrs={
                    'id': 'id_title',
                    'class': 'form-control',
                    'placeholder': 'e.g. Annual Tech Summit',
                }
            ),
            'description': forms.Textarea(
                attrs={
                    'id': 'id_description',
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': 'Brief overview of the event agenda and highlights...',
                }
            ),
            'venue': forms.TextInput(
                attrs={
                    'id': 'id_venue',
                    'class': 'form-control',
                    'placeholder': 'e.g. Grand Innovation Hall, Building A',
                }
            ),
            'event_date': forms.DateInput(
                attrs={
                    'id': 'id_event_date',
                    'class': 'form-control',
                    'type': 'date',
                }
            ),
            'capacity': forms.NumberInput(
                attrs={
                    'id': 'id_capacity',
                    'class': 'form-control',
                    'min': 1,
                }
            ),
            'status': forms.Select(
                attrs={
                    'id': 'id_status',
                    'class': 'form-select',
                }
            ),
        }

    def clean_event_code(self):
        code = (self.cleaned_data.get('event_code') or '').strip()
        if not code:
            raise forms.ValidationError('Event code is required.')
        qs = Event.objects.filter(event_code__iexact=code)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(
                f'An event with code "{code}" already exists.'
            )
        return code

    def clean_title(self):
        title = (self.cleaned_data.get('title') or '').strip()
        if not title:
            raise forms.ValidationError('Event title is required.')
        return title

    def clean_venue(self):
        venue = (self.cleaned_data.get('venue') or '').strip()
        if not venue:
            raise forms.ValidationError('Event venue is required.')
        return venue

    def clean_capacity(self):
        capacity = self.cleaned_data.get('capacity')
        if capacity is None or capacity < 1:
            raise forms.ValidationError('Capacity must be a positive number (at least 1).')
        return capacity


class ParticipantForm(forms.ModelForm):
    class Meta:
        model = Participant
        fields = [
            'participant_id',
            'full_name',
            'email',
            'event',
            'attendance_status',
        ]
        widgets = {
            'participant_id': forms.TextInput(
                attrs={
                    'id': 'id_participant_id',
                    'class': 'form-control',
                    'placeholder': 'e.g. PRT-2026-001',
                }
            ),
            'full_name': forms.TextInput(
                attrs={
                    'id': 'id_full_name',
                    'class': 'form-control',
                    'placeholder': 'e.g. Elena Rostova',
                }
            ),
            'email': forms.EmailInput(
                attrs={
                    'id': 'id_email',
                    'class': 'form-control',
                    'placeholder': 'e.g. elena.rostova@example.com',
                }
            ),
            'event': forms.Select(
                attrs={
                    'id': 'id_event',
                    'class': 'form-select',
                }
            ),
            'attendance_status': forms.Select(
                attrs={
                    'id': 'id_attendance_status',
                    'class': 'form-select',
                }
            ),
        }

    def clean_participant_id(self):
        pid = (self.cleaned_data.get('participant_id') or '').strip()
        if not pid:
            raise forms.ValidationError('Participant ID is required.')
        qs = Participant.objects.filter(participant_id__iexact=pid)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(
                f'A participant with ID "{pid}" already exists.'
            )
        return pid

    def clean_full_name(self):
        name = (self.cleaned_data.get('full_name') or '').strip()
        if not name:
            raise forms.ValidationError('Full name is required.')
        return name

    def clean(self):
        cleaned_data = super().clean()
        event = cleaned_data.get('event')
        attendance_status = cleaned_data.get('attendance_status')

        if event and attendance_status != Participant.ATTENDANCE_CANCELLED:
            active_qs = event.participants.exclude(
                attendance_status=Participant.ATTENDANCE_CANCELLED
            )
            if self.instance and self.instance.pk:
                active_qs = active_qs.exclude(pk=self.instance.pk)
            if active_qs.count() >= event.capacity:
                self.add_error(
                    'event',
                    f'"{event.title}" has reached its maximum capacity of {event.capacity}.',
                )
        return cleaned_data
