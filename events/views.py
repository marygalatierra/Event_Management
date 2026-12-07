import base64
import binascii
import json

from django.contrib import messages
from django.contrib.auth import authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .forms import EventForm, LoginForm, ParticipantForm
from .models import Event, Participant


class CustomLoginView(LoginView):
    template_name = 'events/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True


@login_required
@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been signed out safely.')
    return redirect('login')


@login_required
def dashboard(request):
    total_events = Event.objects.count()
    upcoming_events_qs = (
        Event.objects.filter(status=Event.STATUS_UPCOMING)
        .annotate(annotated_participant_count=Count('participants'))
        .order_by('event_date', 'title')
    )
    upcoming_events_count = upcoming_events_qs.count()
    total_participants = Participant.objects.count()
    attended_participants = Participant.objects.filter(
        attendance_status=Participant.ATTENDANCE_ATTENDED
    ).count()

    context = {
        'total_events': total_events,
        'upcoming_events_count': upcoming_events_count,
        'total_participants': total_participants,
        'attended_participants': attended_participants,
        'upcoming_events': upcoming_events_qs,
        'active_nav': 'dashboard',
    }
    return render(request, 'events/dashboard.html', context)


# ---------------------------------------------------------------------------
# Event CRUD Views
# ---------------------------------------------------------------------------


@login_required
def event_list(request):
    query = (request.GET.get('q') or '').strip()
    events = Event.objects.annotate(
        annotated_participant_count=Count('participants')
    ).order_by('event_date', 'title')

    if query:
        events = events.filter(
            Q(title__icontains=query)
            | Q(venue__icontains=query)
            | Q(event_code__icontains=query)
        )

    context = {
        'events': events,
        'search_query': query,
        'active_nav': 'events',
    }
    return render(request, 'events/event_list.html', context)


@login_required
def event_detail(request, pk):
    event = get_object_or_404(
        Event.objects.annotate(annotated_participant_count=Count('participants')),
        pk=pk,
    )
    participants = event.participants.all()
    context = {
        'event': event,
        'participants': participants,
        'active_nav': 'events',
    }
    return render(request, 'events/event_detail.html', context)


@login_required
def event_create(request):
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save()
            messages.success(
                request,
                f'Event "{event.title}" ({event.event_code}) was created successfully.',
            )
            return redirect('event_list')
        messages.error(request, 'Please correct the errors below and try again.')
    else:
        form = EventForm()

    context = {
        'form': form,
        'page_title': 'Add New Event',
        'submit_label': 'Create Event',
        'is_edit': False,
        'active_nav': 'add_event',
    }
    return render(request, 'events/event_form.html', context)


@login_required
def event_update(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            updated_event = form.save()
            messages.success(
                request,
                f'Event "{updated_event.title}" ({updated_event.event_code}) was updated.',
            )
            return redirect('event_list')
        messages.error(request, 'Please correct the errors below and try again.')
    else:
        form = EventForm(instance=event)

    context = {
        'form': form,
        'event': event,
        'page_title': f'Edit Event: {event.title}',
        'submit_label': 'Save Changes',
        'is_edit': True,
        'active_nav': 'events',
    }
    return render(request, 'events/event_form.html', context)


@login_required
def event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        event_title = event.title
        event_code = event.event_code
        event.delete()
        messages.success(
            request,
            f'Event "{event_title}" ({event_code}) has been deleted.',
        )
        return redirect('event_list')

    context = {
        'event': event,
        'active_nav': 'events',
    }
    return render(request, 'events/event_confirm_delete.html', context)


# ---------------------------------------------------------------------------
# Participant CRUD Views
# ---------------------------------------------------------------------------


@login_required
def participant_list(request):
    query = (request.GET.get('q') or '').strip()
    status_filter = (request.GET.get('status') or '').strip()

    participants = Participant.objects.select_related('event').all()
    if query:
        participants = participants.filter(
            Q(participant_id__icontains=query)
            | Q(full_name__icontains=query)
            | Q(email__icontains=query)
            | Q(event__title__icontains=query)
        )
    if status_filter:
        participants = participants.filter(attendance_status=status_filter)

    context = {
        'participants': participants,
        'search_query': query,
        'status_filter': status_filter,
        'status_choices': Participant.ATTENDANCE_CHOICES,
        'active_nav': 'participants',
    }
    return render(request, 'events/participant_list.html', context)


@login_required
def participant_create(request):
    initial = {}
    preselected_event_id = request.GET.get('event')
    if preselected_event_id and preselected_event_id.isdigit():
        if Event.objects.filter(pk=int(preselected_event_id)).exists():
            initial['event'] = int(preselected_event_id)

    if request.method == 'POST':
        form = ParticipantForm(request.POST)
        if form.is_valid():
            participant = form.save()
            messages.success(
                request,
                f'Participant "{participant.full_name}" ({participant.participant_id}) was registered.',
            )
            return redirect('participant_list')
        messages.error(request, 'Please correct the errors below and try again.')
    else:
        form = ParticipantForm(initial=initial)

    context = {
        'form': form,
        'page_title': 'Register Participant',
        'submit_label': 'Save Participant',
        'is_edit': False,
        'active_nav': 'participants',
    }
    return render(request, 'events/participant_form.html', context)


@login_required
def participant_update(request, pk):
    participant = get_object_or_404(Participant, pk=pk)
    if request.method == 'POST':
        form = ParticipantForm(request.POST, instance=participant)
        if form.is_valid():
            updated = form.save()
            messages.success(
                request,
                f'Participant "{updated.full_name}" ({updated.participant_id}) was updated.',
            )
            return redirect('participant_list')
        messages.error(request, 'Please correct the errors below and try again.')
    else:
        form = ParticipantForm(instance=participant)

    context = {
        'form': form,
        'participant': participant,
        'page_title': f'Edit Participant: {participant.full_name}',
        'submit_label': 'Save Changes',
        'is_edit': True,
        'active_nav': 'participants',
    }
    return render(request, 'events/participant_form.html', context)


@login_required
def participant_delete(request, pk):
    participant = get_object_or_404(Participant, pk=pk)
    if request.method == 'POST':
        name = participant.full_name
        pid = participant.participant_id
        participant.delete()
        messages.success(
            request,
            f'Participant "{name}" ({pid}) has been removed.',
        )
        return redirect('participant_list')

    context = {
        'participant': participant,
        'active_nav': 'participants',
    }
    return render(request, 'events/participant_confirm_delete.html', context)


# ---------------------------------------------------------------------------
# JSON API Endpoint (/api/events/)
# ---------------------------------------------------------------------------


def _authenticate_api_request(request):
    """Allow authenticated Django sessions or HTTP Basic Auth (for Postman)."""
    if request.user and request.user.is_authenticated:
        return request.user

    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    if auth_header.startswith('Basic '):
        encoded_credentials = auth_header[6:].strip()
        try:
            decoded = base64.b64decode(encoded_credentials).decode('utf-8')
            username, password = decoded.split(':', 1)
        except (binascii.Error, UnicodeDecodeError, ValueError):
            return None

        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_active:
            return user

    return None


def _serialize_event(event):
    return {
        'id': event.id,
        'event_code': event.event_code,
        'title': event.title,
        'description': event.description,
        'venue': event.venue,
        'event_date': event.event_date.isoformat(),
        'capacity': event.capacity,
        'participant_count': event.participant_count,
        'status': event.status,
    }


@csrf_exempt
def api_events(request):
    user = _authenticate_api_request(request)
    if user is None:
        response = JsonResponse(
            {'error': 'Authentication credentials were not provided or are invalid.'},
            status=401,
        )
        response['WWW-Authenticate'] = 'Basic realm="Event Management API"'
        return response

    if request.method == 'GET':
        query = (request.GET.get('q') or '').strip()
        queryset = Event.objects.annotate(
            annotated_participant_count=Count('participants')
        ).order_by('event_date', 'title')

        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(venue__icontains=query)
                | Q(event_code__icontains=query)
            )

        data = [_serialize_event(event) for event in queryset]
        return JsonResponse(data, safe=False, status=200)

    if request.method == 'POST':
        try:
            payload = json.loads(request.body.decode('utf-8') or '{}')
        except (UnicodeDecodeError, json.JSONDecodeError):
            return JsonResponse(
                {'error': 'Invalid JSON payload.'},
                status=400,
            )

        if not isinstance(payload, dict):
            return JsonResponse(
                {'error': 'JSON body must be an object.'},
                status=400,
            )

        form_data = {
            'event_code': payload.get('event_code', ''),
            'title': payload.get('title', ''),
            'description': payload.get('description', ''),
            'venue': payload.get('venue', ''),
            'event_date': payload.get('event_date', ''),
            'capacity': payload.get('capacity', 50),
            'status': payload.get('status', Event.STATUS_UPCOMING),
        }

        form = EventForm(form_data)
        if form.is_valid():
            event = form.save()
            return JsonResponse(_serialize_event(event), status=201)

        errors = {field: list(messages_list) for field, messages_list in form.errors.items()}
        return JsonResponse({'errors': errors}, status=400)

    return JsonResponse(
        {'error': f'Method {request.method} not allowed.'},
        status=405,
    )
