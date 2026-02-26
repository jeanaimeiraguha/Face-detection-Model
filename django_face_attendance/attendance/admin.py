from django.contrib import admin
from .models import Person, AttendanceRecord


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'registered_at')
    list_filter = ('registered_at',)
    search_fields = ('full_name',)
    readonly_fields = ('registered_at',)


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'person', 'date', 'timestamp')
    list_filter = ('date', 'person')
    search_fields = ('person__full_name',)
    readonly_fields = ('timestamp',)
    raw_id_fields = ('person',)