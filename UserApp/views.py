from django.shortcuts import render
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import UserDataSerializer
import csv
from django.http import HttpResponse, Http404
from .models import UserData, UserInfo
import json
import re
import zipfile
from io import BytesIO
import os
from django.conf import settings
from datetime import datetime


class CreateUserAPIView(APIView):
    def post(self, request):
        serializer = UserDataSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "User created successfully", "data": serializer.data},
                status=status.HTTP_201_CREATED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


"""class ExportAPIView(APIView):
    def get(self, request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="users_data.csv"'

        writer = csv.writer(response)

        users = UserData.objects.all()

        all_headers = set()
        processed_data = []
        for user in users:
            row = {
                "Name": user.name,
                "City": user.city,
                "Mobile Number": user.mobile_number,
                "Status": "Active" if user.status else "Inactive"
            }

            custom = user.custom_form_data 
            if isinstance(custom, str):
                try:
                    custom = json.loads(custom)
                except:
                    custom = []

            if not isinstance(custom, list):
                custom = []

            for item in custom:
                if isinstance(item, dict):
                    for  details in item.items():
                        if isinstance(details, dict):
                            for key, value in details.items():

                                column_name = key
                                if isinstance(value, list):
                                    value = ", ".join(value)

                                row[column_name] = value
                                all_headers.add(column_name)

            processed_data.append(row)
        base_headers = ["Name", "City", "Mobile Number", "Status"]
        dynamic_headers = sorted(all_headers)

        final_headers = base_headers + dynamic_headers

        writer.writerow(final_headers)

        for row in processed_data:
            writer.writerow([row.get(col, "") for col in final_headers])

        return response"""


"""class ExportAPIView(APIView):

    def get(self, request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="users_data.csv"'
        writer = csv.writer(response)
        users = UserData.objects.all()
        model_fields = [
            field.name for field in UserData._meta.fields
            if field.name not in ["id", "custom_form_data"]
        ]

        def format_header(field):
            field = re.sub(r'([a-z])([A-Z])', r'\1 \2', field)  
            return field.replace("_", " ").title()

        dynamic_headers = set()
        processed_data = []
        for user in users:
            row = {}
            for field in model_fields:
                value = getattr(user, field)

                if field == "status":
                    value = "Active" if value else "Inactive"

                row[format_header(field)] = value

            custom = user.custom_form_data 
            print(custom)

            if isinstance(custom, str):
                try:
                    custom = json.loads(custom)
                except:
                    custom = []

            if not isinstance(custom, list):
                custom = []

            for item in custom:
                if isinstance(item, dict):
                    for _, details in item.items():  
                        if isinstance(details, dict):
                            for key, value in details.items():

                                header = format_header(key)

                                if isinstance(value, list):
                                    value = ", ".join(value)

                                row[header] = value
                                dynamic_headers.add(header)

            processed_data.append(row)

        base_headers = [format_header(f) for f in model_fields]
        final_headers = base_headers + sorted(dynamic_headers)

        writer.writerow(final_headers)
        for row in processed_data:
            writer.writerow([row.get(col, "") for col in final_headers])

        return response"""


class ExportAPIView(APIView):
    def get(self, request):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="users_data.csv"'

        writer = csv.writer(response)

        users = UserData.objects.all()
        print("users:", users.count())

        def format_header(field):
            field = re.sub(r"([a-z])([A-Z])", r"\1 \2", field)
            return field.replace("_", " ").title()

        all_headers = set()
        processed_data = []
        for user in users:
            row = {
                "Name": user.name,
                "City": user.city,
                "Mobile Number": user.mobile_number,
                "Status": "Active" if user.status else "Inactive",
            }

            custom = user.custom_form_data
            # print("len(custom):", len(custom))
            # print("custom type:", type(custom))
            # print("custom data :", custom)
            if isinstance(custom, str):
                try:
                    custom = json.loads(custom)
                except:
                    custom = []

            if not isinstance(custom, list):
                custom = []

            # for item in custom:
            if len(custom) == 0:
                processed_data.append(row)
                continue
            # print("custom data 191 :", custom)

            item = custom[0]

            if not isinstance(item, dict):
                continue
            details = next(iter(item.values()), None)
            if not isinstance(details, dict):
                continue
            for key, value in details.items():
                header = format_header(key)
                row[header] = " ,".join(value) if isinstance(value, list) else value
                all_headers.add(header)

            processed_data.append(row)

        # print("processed_data:", processed_data)
        base_headers = ["Name", "City", "Mobile Number", "Status"]
        dynamic_headers = sorted(all_headers)
        final_headers = base_headers + dynamic_headers

        # print("custom:", custom)
        writer.writerow(final_headers)

        for row in processed_data:
            writer.writerow([row.get(col, "") for col in final_headers])

        return response


"""class DownloadProfileImagesZip(APIView):

    def get(self, request):
        zip_buffer = BytesIO()

        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:

            users = UserInfo.objects.all()

            for user in users:
                if user.profile_image:
                    try:
                        file_path = user.profile_image.path

                        if os.path.exists(file_path):
                            zip_file.write(
                                file_path, arcname=os.path.basename(file_path)
                            )
                        else:
                            print("File not found:", file_path)

                    except Exception as e:
                        print("Error:", e)

        zip_filename = f"profile_images_{int(datetime.now().timestamp())}.zip"
        zip_path = os.path.join(settings.MEDIA_ROOT, zip_filename)

        with open(zip_path, "wb") as f:
            f.write(zip_buffer.getvalue())

        return Response(
            {
                "download_url": request.build_absolute_uri(
                    settings.MEDIA_URL + zip_filename
                ),
                "timestamp": str(datetime.now().strftime("%Y/%m/%d_%H:%M:%S")),
            }
        )"""


class DownloadProfileImagesZip(APIView):
    def get(self, request):
        try:
            user_ids_param = request.GET.get("user_ids", "")
            user_ids = user_ids_param.split(",") if user_ids_param else []

            if user_ids:
                users = UserInfo.objects.filter(id__in=user_ids)
            else:
                users = UserInfo.objects.all()

            if not users.exists():
                raise Http404("No users found")
            zip_buffer = BytesIO()

            with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zipf:

                for user in users:
                    if not user.profile_image:
                        continue
                    file_path = user.profile_image.path

                    if not os.path.exists(file_path):
                        continue
                    original_filename = os.path.basename(file_path)
                    prefix, extension = os.path.splitext(original_filename)
                    modified_filename = f"user_{user.id}{extension}"
                    zipf.write(file_path, arcname=modified_filename)

            zip_buffer.seek(0)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            zip_filename = f"profile_images_{timestamp}.zip"
            zip_path = os.path.join(settings.MEDIA_ROOT, zip_filename)

            with open(zip_path, "wb") as f:
                f.write(zip_buffer.getvalue())

            file_url = request.build_absolute_uri(settings.MEDIA_URL + zip_filename)

            return Response(
                {
                    "download_url": file_url,
                    "timestamp": str(datetime.now().strftime("%Y/%m/%d_%H:%M:%S")),
                }
            )

        except Exception as e:
            return HttpResponse(f"Error: {str(e)}", status=400)
