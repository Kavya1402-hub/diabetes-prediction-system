from cryptography.exceptions import InvalidTag
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.cache import cache
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from blockchain import chain
from ml import predict as ml
from .crypto import decrypt, encrypt
from .forms import SignupForm, TestForm
from .models import AuditLog, Profile, Record
from .report import build_pdf

def audit(request, action, record=None):
    AuditLog.objects.create(user_ref=request.user.id, action=action, record_ref=record)

def home(request):
    return render(request, "home.html")

def signup(request):
    form = SignupForm(request.POST or None)
    if form.is_valid():
        with transaction.atomic():
            user = form.save()
            Profile.objects.create(user=user, name_enc=encrypt(form.cleaned_data["name"], user.id))
        login(request, user)
        return redirect("dashboard")
    return render(request, "form.html", {"form": form, "title": "Create account", "button": "Create account"})

class Login(LoginView):
    """Five failed attempts per email and address locks for 15 minutes."""
    template_name = "form.html"
    extra_context = {"title": "Log in", "button": "Log in"}

    def key(self):
        return f"fail:{self.request.META.get('REMOTE_ADDR')}:{self.request.POST.get('username', '').lower()}"

    def post(self, request, *args, **kwargs):
        if cache.get(self.key(), 0) >= 5:
            return HttpResponse("Too many attempts. Try again in 15 minutes.", status=429)
        data = request.POST.copy()
        data["username"] = data.get("username", "").lower()
        request.POST = data
        return super().post(request, *args, **kwargs)

    def form_invalid(self, form):
        cache.set(self.key(), cache.get(self.key(), 0) + 1, 900)
        return super().form_invalid(form)

    def form_valid(self, form):
        cache.delete(self.key())
        return super().form_valid(form)

def patient_name(user):
    return decrypt(user.profile.name_enc, user.id)

@login_required
def dashboard(request):
    return render(request, "dashboard.html", {"name": patient_name(request.user)})

@never_cache
@login_required
def predict(request):
    form = TestForm(request.POST or None)
    if form.is_valid():
        try:
            data = {**ml.predict(form.cleaned_data), "inputs": form.cleaned_data}
        except FileNotFoundError:
            messages.error(request, "The model is not trained yet.")
        else:
            record = Record(user=request.user, data_enc=encrypt(data, request.user.id))
            record.tx_hash = chain.register(record.id, record.data_enc)
            record.save()
            audit(request, "predict", record.id)
            return redirect("result", record.id)
    return render(request, "form.html", {"form": form, "title": "New prediction",
                                         "button": "Predict diabetes", "reset": True})

def load(request, pk):
    """Ownership is part of the query, so another patient's id gives a 404."""
    record = get_object_or_404(Record, pk=pk, user=request.user)
    state = chain.status(record.id, record.data_enc)
    try:
        data = decrypt(record.data_enc, request.user.id)
    except InvalidTag:
        data, state = None, "altered"
    if state == "altered":
        audit(request, "integrity_warning", record.id)
    return record, data, state

@never_cache
@login_required
def result(request, pk):
    record, data, state = load(request, pk)
    return render(request, "result.html", {"r": record, "d": data, "state": state,
                                           "name": patient_name(request.user)})

@never_cache
@login_required
def history(request):
    rows = []
    for r in Record.objects.filter(user=request.user).order_by("-created"):
        try:
            rows.append((r, decrypt(r.data_enc, request.user.id)))
        except InvalidTag:
            rows.append((r, None))
    return render(request, "history.html", {"rows": rows})

@never_cache
@login_required
def download(request, pk):
    record, data, state = load(request, pk)
    if state == "altered":
        return HttpResponse("Integrity warning: this record was altered. Download blocked.", status=409)
    pdf = build_pdf(patient_name(request.user), record.id, f"{record.created:%Y-%m-%d %H:%M} UTC",
                    data, state, record.tx_hash)
    audit(request, "download", record.id)
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="report-{record.id}.pdf"'
    return response

@require_POST
@login_required
def delete(request, pk):
    get_object_or_404(Record, pk=pk, user=request.user).delete()
    audit(request, "delete", pk)
    return redirect("history")
