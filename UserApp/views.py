from django.shortcuts import render
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import UserDataSerializer
import csv
from django.http import HttpResponse
from .models import UserData
import json
import re

class CreateUserAPIView(APIView):
    def post(self, request):
        serializer = UserDataSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            return Response({
                "message": "User created successfully",
                "data": serializer.data
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
'''class ExportAPIView(APIView):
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

        return response'''



'''class ExportAPIView(APIView):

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

        return response'''
class ExportAPIView(APIView):
    def get(self, request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="users_data.csv"'

        writer = csv.writer(response)

        users = UserData.objects.all()
        def format_header(field):
            field = re.sub(r'([a-z])([A-Z])', r'\1 \2', field)  
            return field.replace("_", " ").title()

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
            
            item = custom[0]
            if not isinstance(item,dict):
                continue
            details=next(iter(custom[0].values()),None)
            if not isinstance(details,dict):
                continue
            for key ,value in details.items():
                header=format_header(key)
                row[header]=" ,".join(value) if isinstance(value,list) else value 
                all_headers.add(header)
                
            processed_data.append(row)
        base_headers = ["Name", "City", "Mobile Number", "Status"]
        dynamic_headers = sorted(all_headers)
        final_headers = base_headers + dynamic_headers

        writer.writerow(final_headers)

        for row in processed_data:
            writer.writerow([row.get(col, "") for col in final_headers])

        return response

    