from django.urls import path
import aco.views

urlpatterns = [
    path('',aco.views.login,name='login'),
    path('login', aco.views.login, name='login'),
    path('forg_pass', aco.views.forg_pass, name='forg_pass'),

    path('admin_home', aco.views.admin_home, name='admin_home'),
    path('staff_home', aco.views.staff_home, name='staff_home'),

    path('update_pr_adm', aco.views.update_pr_adm, name='update_pr_adm'),
    path('update_pr_staff', aco.views.update_pr_staff, name='update_pr_staff'),

    path('mnge_branches_adm', aco.views.mnge_branches_adm, name='mnge_branches_adm'),
    path('account_type_adm', aco.views.account_type_adm, name='account_type_adm'),
    path('edit_account_type_adm/<int:id>/', aco.views.edit_account_type_adm, name='edit_account_type_adm'),
    path('delete_account_type_adm/<int:id>/', aco.views.delete_account_type_adm, name='delete_account_type_adm'),

    path('edit_branch_adm/<id>', aco.views.edit_branch_adm, name='edit_branch_adm'),
    path('delete_branch_adm/<id>', aco.views.delete_branch_adm, name='delete_branch_adm'),

    path('view_staff_adm',aco.views.view_staff_adm,name='view_staff_adm'),
    path('add_staff_adm',aco.views.add_staff_adm,name='add_staff_adm'),
    path('block_staff_adm/<int:id>/', aco.views.block_staff_adm, name='block_staff_adm'),
    path('allow_staff_adm/<int:id>/', aco.views.allow_staff_adm, name='allow_staff_adm'),
    path('remove_staff_adm/<int:id>/', aco.views.remove_staff_adm, name='remove_staff_adm'),
    path('chage_brnch_stf_adm/<int:id>/', aco.views.chage_brnch_stf_adm, name='chage_brnch_stf_adm'),

    path('accounts_adm/<id>', aco.views.accounts_adm, name='accounts_adm'),
    path('account_br_adm/<id>', aco.views.account_br_adm, name='account_br_adm'),
    path('edit_account_adm/<id>/', aco.views.edit_account_adm, name='edit_account_adm'),
    path("delete_account_adm/<int:id>/", aco.views.delete_account_adm, name="delete_account_adm"),

    path('account_br_stf/<id>/', aco.views.account_br_stf, name='account_br_stf'),
    path('edit_account_stf/<id>/', aco.views.edit_account_stf, name='edit_account_stf'),
    path("delete_account_stf/<int:id>/", aco.views.delete_account_stf, name="delete_account_stf"),

    path('transaction_br_adm/<int:id>', aco.views.transaction_br_adm, name='transaction_br_adm'),
    path("transaction_rec_dwnlod_adm/<int:id>/", aco.views.transaction_rec_dwnlod_adm, name="transaction_rec_dwnlod_adm"),
    path('transaction_br_stf/<int:id>', aco.views.transaction_br_stf, name='transaction_br_stf'),
    path("transaction_receipt_download_staff/<int:id>/", aco.views.transaction_receipt_download_staff,name="transaction_receipt_download_staff"),

    path('ledger_br_adm/<int:branch_id>/', aco.views.ledger_br_adm, name='ledger_br_adm'),
    path("pnl_br_adm/<int:branch_id>/", aco.views.pnl_br_adm, name="pnl_br_adm"),
    path("balance_sheet_br_adm/<int:branch_id>/", aco.views.balance_sheet_br_adm, name="balance_sheet_br_adm"),
    path("logo_br_adm/<int:id>/", aco.views.logo_br_adm, name="logo_br_adm"),

    path('ledger_br_stf/<int:branch_id>/', aco.views.ledger_br_stf, name='ledger_br_stf'),
    path("pnl_br_stf/<int:branch_id>/", aco.views.pnl_br_stf, name="pnl_br_stf"),
    path("balance_sheet_br_stf/<int:branch_id>/", aco.views.balance_sheet_br_stf, name="balance_sheet_br_stf"),
    path("logo_br_adm/<int:id>/", aco.views.logo_br_adm, name="logo_br_adm"),


    path('logout', aco.views.logout, name='logout'),
]