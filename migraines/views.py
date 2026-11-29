from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .forms import MigraineLogForm
from .models import MigraineLog


def _is_patient(user):
    return getattr(user, 'role', None) == 'patient'


def _is_doctor(user):
    return getattr(user, 'role', None) == 'doctor'


@login_required
def migraine_list(request):
    if not _is_patient(request.user):
        return HttpResponseForbidden("Only patients can view personal migraine logs.")

    logs = (
        MigraineLog.objects.filter(patient=request.user)
        .select_related('patient')
        .prefetch_related('symptoms', 'triggers')
    )
    return render(request, 'migraines/migraine_list.html', {'logs': logs})


@login_required
def migraine_create(request):
    if not _is_patient(request.user):
        return HttpResponseForbidden("Only patients can create migraine logs.")

    if request.method == 'POST':
        form = MigraineLogForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                migraine_log = form.save(commit=False)
                migraine_log.patient = request.user
                migraine_log.save()
                form.save_m2m()
            messages.success(request, "Migraine episode logged successfully.")
            return redirect('migraine_list')
        messages.error(request, "Please correct the errors below before saving.")
    else:
        form = MigraineLogForm()

    return render(
        request,
        'migraines/migraine_form.html',
        {'form': form, 'action': 'Log New'},
    )


@login_required
def migraine_update(request, pk):
    if not _is_patient(request.user):
        return HttpResponseForbidden("Only patients can edit personal migraine logs.")

    migraine_log = get_object_or_404(MigraineLog, pk=pk, patient=request.user)

    if request.method == 'POST':
        form = MigraineLogForm(request.POST, instance=migraine_log)
        if form.is_valid():
            with transaction.atomic():
                updated_log = form.save(commit=False)
                updated_log.patient = request.user
                updated_log.save()
                form.save_m2m()
            messages.success(request, "Migraine episode updated successfully.")
            return redirect('migraine_list')
        messages.error(request, "Please correct the errors below before updating.")
    else:
        form = MigraineLogForm(instance=migraine_log)

    return render(
        request,
        'migraines/migraine_form.html',
        {'form': form, 'action': 'Edit', 'log': migraine_log},
    )


@login_required
def migraine_delete(request, pk):
    if not _is_patient(request.user):
        return HttpResponseForbidden("Only patients can delete personal migraine logs.")

    migraine_log = get_object_or_404(MigraineLog, pk=pk, patient=request.user)

    if request.method == 'POST':
        with transaction.atomic():
            migraine_log.delete()
        messages.success(request, "Migraine episode deleted.")
        return redirect('migraine_list')

    return render(
        request,
        'migraines/migraine_confirm_delete.html',
        {'log': migraine_log},
    )


@login_required
def doctor_shared_logs(request):
    if not _is_doctor(request.user):
        return HttpResponseForbidden("Only doctors can view shared patient records.")

    shared_logs = (
        MigraineLog.objects.filter(is_shared_with_doctor=True)
        .select_related('patient')
        .prefetch_related('symptoms', 'triggers')
    )
    return render(
        request,
        'migraines/doctor_shared_logs.html',
        {'logs': shared_logs},
    )