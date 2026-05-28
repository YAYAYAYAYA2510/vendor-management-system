from django.urls import path
from . import views


urlpatterns=[
    path('',views.index,name='index'),
    path('forms/',views.dashboard_view,name='forms'),
    path('quotation/create/<str:rfq_vendor_id>/',views.create_vendor_quotation,name='create_vendor_quotation'),
    path('quotation/compare/<str:rfq_id>/',views.quotation_comparison,name='quotation_comparison'),
    path('bom/create/',views.create_bom,name='create_bom'),
    path('bom/list/',views.bom_list,name='bom_list'),
    path('bom/generate-rfq/<int:bom_id>/',views.generate_rfq_from_bom,name='generate_rfq_from_bom'),
    path('rfq/<int:rfq_id>/',views.rfq_detail,name='rfq_detail'),
    path('bom/upload-excel/',views.upload_bom_excel,name='upload_bom_excel'),
    path('procurement/dashboard/<int:rfq_id>/',views.procurement_dashboard,name='procurement_dashboard'),
    path('parts/upload-excel/',views.upload_parts_excel,name='upload_parts_excel'),
    path('parts_list/',views.part_list,name='parts_list'),
    path('inventory/',views.inventory,name='inventory'),
    ]