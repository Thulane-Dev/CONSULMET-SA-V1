from django.shortcuts import render, get_object_or_404, redirect
from .models import TeamModel
from django.contrib import messages
from django.utils.text import slugify
import os
from weasyprint import HTML
import urllib.parse

import qrcode
from io import BytesIO
from django.core.files import File
from django.urls import reverse
from django.http import HttpResponse
from django.contrib.staticfiles import finders

from reportlab.pdfgen import canvas


# ===============================
# Index View (List + Add Member)
# ===============================

def IndexView(request):
    team = TeamModel.objects.all().order_by('-created_at')

    # ===== Add Team Member =====
    if request.method == "POST" and "add_team" in request.POST:

        team_member = TeamModel.objects.create(
            full_name=request.POST.get("name"),
            role=request.POST.get("role"),
            phone=request.POST.get("phone"),
            office=request.POST.get("office_no"),
            email=request.POST.get("email"),
            qualifications=request.POST.get("qualifications"),
        )

        # member name
        member_name = slugify(team_member.full_name)

        # ✅ Build live card URL
        card_url = request.build_absolute_uri(
            reverse("team_card", args=[team_member.uuid, member_name])
        )

        # ✅ Generate QR Code (convert for PDF compatibility)
        qr_img = qrcode.make(card_url).convert("RGB")

        # ✅ Save QR into buffer
        buffer = BytesIO()
        qr_img.save(buffer, format="PNG")

        # ✅ VERY IMPORTANT (fixes missing file problem)
        buffer.seek(0)

        filename = f"{team_member.uuid}.png"

        # ✅ Save into ImageField properly
        team_member.qr_code.save(filename, File(buffer), save=True)

        # member name
        # member_name = slugify(team_member.full_name)
        # return redirect("team_card", team_member.uuid, member_name)

        messages.success(
            request,
            f"Team member '{team_member.full_name}' has been added successfully."
        )
        return redirect("index")

    # ===== Update Team Member =====
    if request.method == "POST" and "update_member" in request.POST:
        uuid = request.POST.get("member_uuid")
        member = get_object_or_404(TeamModel, uuid=uuid)
        member.full_name = request.POST.get("name")
        member.role = request.POST.get("role")
        member.phone = request.POST.get("phone")
        member.office = request.POST.get("office_no")
        member.email = request.POST.get("email")
        member.qualifications = request.POST.get("qualifications")
        member.save()

        # member name
        member_name = slugify(member.full_name)
        return redirect("team_card", member.uuid, member_name)

    # ===== Delete Team Member =====
    if request.method == "POST" and "delete_member" in request.POST:
        uuid = request.POST.get("member_uuid")
        member = get_object_or_404(TeamModel, uuid=uuid)

        if member.qr_code:
            if os.path.isfile(member.qr_code.path):
                os.remove(member.qr_code.path)

        messages.success(
            request, f"Team member '{member.full_name}' has been removed successfully."
        )

        member.delete()

        return redirect("index")

    context = {
        "team": team,
    }

    return render(request, "client/index.html", context)


# ============= Index Partial View =============
def IndexPartialView(request, query):
    team = TeamModel.objects.filter(full_name__icontains=query)

    context = {
        "team": team,
        "page": "partials/index_partial.html",
    }

    if request.htmx:
        return render(request, "partials/index_partial.html", context)
    return render(request, "client/base.html", context)


# ============= Main Search View  =============
def MainSearchView(request):
    if request.method == "POST":
        query = request.POST.get("query", "").strip()

    return IndexPartialView(request, query)

    # ===============================
    # Team Member Details View
    # ===============================


def TeamDetailsView(request, uuid, slug):
    member = get_object_or_404(TeamModel, uuid=uuid)

    context = {
        "member": member,
    }

    return render(request, "client/team_details.html", context)


def BusinessCardPreview(request, uuid):
    member = get_object_or_404(TeamModel, uuid=uuid)

    context = {
        "member": member,
    }

    return render(request, "client/business_card_preview.html", context)


# ===============================
# Download Business Card PDF
# ===============================

# def download_business_card(request, uuid):

#     member = get_object_or_404(TeamModel, uuid=uuid)

#     # PDF Response
#     response = HttpResponse(content_type="application/pdf")
#     response["Content-Disposition"] = (
#         f'attachment; filename="{member.full_name}_card.pdf"'
#     )

#     # Create PDF
#     p = canvas.Canvas(response)

#     # Business card size
#     width, height = 350, 200

#     # Title
#     p.setFont("Helvetica-Bold", 14)
#     p.drawString(20, 170, "SiteSafe Pro")

#     # Name
#     p.setFont("Helvetica-Bold", 12)
#     p.drawString(20, 140, member.full_name)

#     # Role
#     p.setFont("Helvetica", 10)
#     p.drawString(20, 125, member.role)

#     # Contact Info
#     p.setFont("Helvetica", 9)
#     p.drawString(20, 100, f"Phone: {member.phone}")
#     p.drawString(20, 85, f"Office: {member.office}")
#     p.drawString(20, 70, f"Email: {member.email}")

#     # ✅ QR Code (only if file exists)
#     if member.qr_code and os.path.exists(member.qr_code.path):
#         p.drawImage(member.qr_code.path, 240, 60, width=90, height=90)
#     else:
#         p.drawString(240, 90, "QR Code Missing")

#     # Finish PDF
#     p.showPage()
#     p.save()

#     return response


# def download_business_card(request, uuid):
#     member = get_object_or_404(TeamModel, uuid=uuid)

#     qr_code_path = None
#     if member.qr_code and os.path.exists(member.qr_code.path):
#         qr_code_path = member.qr_code.path

#     html_string = render(request, "client/business_card.html", {
#         "member": member,
#         "qr_code_path": qr_code_path
#     }).content.decode('utf-8')

#     pdf_file = HTML(string=html_string).write_pdf()

#     response = HttpResponse(pdf_file, content_type='application/pdf')
#     response['Content-Disposition'] = f'attachment; filename="{member.full_name}_card.pdf"'
#     return response


# def download_business_card(request, uuid):
#     member = get_object_or_404(TeamModel, uuid=uuid)

#     qr_code_path = None
#     if member.qr_code and os.path.exists(member.qr_code.path):
#         # Convert path to file URL and encode spaces
#         qr_code_path = 'file://' + urllib.parse.quote(member.qr_code.path)
#         print("QR path:", qr_code_path)

#     html_string = render(request, "client/business_card.html", {
#         "member": member,
#         "qr_code_path": qr_code_path
#     }).content.decode('utf-8')

#     pdf_file = HTML(string=html_string).write_pdf()

#     response = HttpResponse(pdf_file, content_type='application/pdf')
#     response['Content-Disposition'] = f'attachment; filename="{member.full_name}_card.pdf"'
#     return response


def download_business_card(request, uuid):
    member = get_object_or_404(TeamModel, uuid=uuid)
    logo_path = finders.find("images/logo_hd.png")

    logo_path = 'file://' + urllib.parse.quote(logo_path)

    # light italic Font
    light_italic_path = finders.find("fonts/Inter_18pt-LightItalic.ttf")
    light_italic = None
    if light_italic_path:
        light_italic = "file://" + urllib.parse.quote(str(light_italic_path))

    # Regular Font
    regular_path = finders.find("fonts/Inter_18pt-Regular.ttf")
    inter_regular = None
    if regular_path:
        inter_regular = "file://" + urllib.parse.quote(str(regular_path))

    # Bold Font
    bold_path = finders.find("fonts/Inter_18pt-ExtraBold.ttf")
    inter_bold = None
    if bold_path:
        inter_bold = "file://" + urllib.parse.quote(str(bold_path))

    qr_code_path = None
    if member.qr_code and os.path.exists(member.qr_code.path):
        # Convert path to file URL and encode spaces
        qr_code_path = 'file://' + urllib.parse.quote(member.qr_code.path)
        # print("QR path:", qr_code_path)

    html_string = render(request, "client/business_card_preview.html", {
        "member": member,
        "qr_code_path": qr_code_path,
        "logo_path": logo_path,
        "light_italic": light_italic,
        "inter_regular": inter_regular,
        "inter_bold": inter_bold,

    }).content.decode('utf-8')

    pdf_file = HTML(
        string=html_string,
        base_url=request.build_absolute_uri("/")  # ✅ THIS FIXES STATIC + FONTS
    ).write_pdf()

    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{member.full_name}_card.pdf"'
    return response
