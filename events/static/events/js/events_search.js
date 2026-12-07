/**
 * Live search for the Events List page using Vanilla ES6+ Fetch API.
 * Queries GET /api/events/?q=... and updates the events table without reload.
 */
(function () {
    'use strict';

    const searchInput = document.getElementById('live-search-input');
    const tableBody = document.getElementById('events-table-body');
    const resultsCount = document.getElementById('events-results-count');
    const searchStatus = document.getElementById('live-search-status');

    if (!searchInput || !tableBody) {
        return;
    }

    const apiUrl = searchInput.dataset.apiUrl || '/api/events/';
    let debounceTimer = null;
    let activeController = null;

    function escapeHtml(value) {
        return String(value ?? '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    function getBadgeClass(status) {
        switch (status) {
            case 'Upcoming':
                return 'badge-upcoming';
            case 'Ongoing':
                return 'badge-ongoing';
            case 'Cancelled':
                return 'badge-cancelled';
            case 'Completed':
            default:
                return 'badge-completed';
        }
    }

    function formatDisplayDate(isoDate) {
        if (!isoDate) {
            return '';
        }
        const parts = isoDate.split('-');
        if (parts.length !== 3) {
            return isoDate;
        }
        const dateObj = new Date(
            Number(parts[0]),
            Number(parts[1]) - 1,
            Number(parts[2])
        );
        if (Number.isNaN(dateObj.getTime())) {
            return isoDate;
        }
        return dateObj.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric',
        });
    }

    function renderRows(events, query) {
        if (resultsCount) {
            const label = events.length === 1 ? 'event' : 'events';
            resultsCount.textContent = `${events.length} ${label}`;
        }

        if (!events.length) {
            const emptyMsg = query
                ? `No events matched "${escapeHtml(query)}".`
                : 'No events found. Add your first event to get started.';
            tableBody.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center py-5 text-muted-slate">
                        ${emptyMsg}
                    </td>
                </tr>
            `;
            return;
        }

        const html = events
            .map((evt) => {
                const id = Number(evt.id);
                const code = escapeHtml(evt.event_code);
                const title = escapeHtml(evt.title);
                const venue = escapeHtml(evt.venue);
                const dateText = escapeHtml(formatDisplayDate(evt.event_date));
                const count = Number(evt.participant_count) || 0;
                const capacity = Number(evt.capacity) || 0;
                const status = escapeHtml(evt.status);
                const badgeClass = getBadgeClass(evt.status);

                return `
                    <tr>
                        <td><span class="ems-code-pill">${code}</span></td>
                        <td>
                            <a href="/events/${id}/" class="fw-semibold text-decoration-none" style="color: var(--ems-text-primary);">
                                ${title}
                            </a>
                        </td>
                        <td class="text-muted-slate">${venue}</td>
                        <td class="text-nowrap">${dateText}</td>
                        <td class="text-nowrap">
                            <span class="fw-semibold">${count}</span>
                            <span class="text-muted-slate">/ ${capacity}</span>
                        </td>
                        <td>
                            <span class="ems-badge ${badgeClass}">${status}</span>
                        </td>
                        <td class="text-end text-nowrap">
                            <a href="/events/${id}/edit/" class="btn btn-sm btn-action-edit btn-edit-event me-1">
                                Edit
                            </a>
                            <a href="/events/${id}/delete/" class="btn btn-sm btn-action-delete btn-delete-event">
                                Delete
                            </a>
                        </td>
                    </tr>
                `;
            })
            .join('');

        tableBody.innerHTML = html;
    }

    async function fetchEvents(query) {
        if (activeController) {
            activeController.abort();
        }
        activeController = new AbortController();

        if (searchStatus) {
            searchStatus.textContent = 'Searching...';
        }

        try {
            const url = `${apiUrl}?q=${encodeURIComponent(query)}`;
            const response = await fetch(url, {
                method: 'GET',
                headers: {
                    Accept: 'application/json',
                },
                credentials: 'same-origin',
                signal: activeController.signal,
            });

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }

            const events = await response.json();
            renderRows(Array.isArray(events) ? events : [], query);
            if (searchStatus) {
                searchStatus.textContent = '';
            }
        } catch (err) {
            if (err.name === 'AbortError') {
                return;
            }
            if (searchStatus) {
                searchStatus.textContent = 'Unable to load search results. Please try again.';
            }
        }
    }

    searchInput.addEventListener('input', (event) => {
        const query = event.target.value.trim();
        window.clearTimeout(debounceTimer);
        debounceTimer = window.setTimeout(() => {
            fetchEvents(query);
        }, 180);
    });
})();
