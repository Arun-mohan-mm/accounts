from django.shortcuts import render, redirect
from .models import *
from django.contrib.auth.models import User, auth
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from decimal import Decimal
from django.core.mail import send_mail
from .decorators import *
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa


@login_required(login_url='login')
@admin_required
def view_staff_adm(request):
    v = Staff_branch.objects.all()
    return render(request,'view_staff_adm.html',{'v':v})


@login_required(login_url='login')
@admin_required
def add_staff_adm(request):
    brn = Branches.objects.all()
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        psw = request.POST.get('password')
        user_name = request.POST.get('user_name')
        branch_id = request.POST.get('branch')  # get selected branch ID

        # check for existing username
        for t in User.objects.all():
            if t.username == user_name:
                messages.error(request, 'Username taken. Please try another')
                return redirect('add_staff_adm')

        # assign branch if selected
        if branch_id:
            # create user
            user = User.objects.create_user(
                username=user_name,
                email=email,
                password=psw,
                first_name=first_name,
                last_name=last_name
            )
            user.save()

            # link to Registration model
            reg = Registration()
            reg.password = psw
            reg.user_role = 'staff'
            reg.user = user
            reg.save()

            branch = Branches.objects.get(id=branch_id)
            stf = Staff_branch()
            stf.staff = reg
            stf.staff_brch = branch
            stf.save()
            messages.success(request, 'Staff added successfully!')
            return redirect('admin_home')
        else:
            messages.success(request, 'Branch not selected. Please add staff with branch.')
            return redirect('add_staff_adm')

    else:
        return render(request, 'add_staff_adm.html', {'brn': brn})


@login_required(login_url='login')
@admin_required
def block_staff_adm(request, id):
    staff = get_object_or_404(User, id=id)
    staff.is_active = False
    staff.save()
    messages.warning(request, f'{staff.first_name} {staff.last_name} has been blocked.')
    return redirect('view_staff_adm')


@login_required(login_url='login')
@admin_required
def allow_staff_adm(request, id):
    staff = get_object_or_404(User, id=id)
    staff.is_active = True
    staff.save()
    messages.warning(request, f'{staff.first_name} {staff.last_name} has been allowed.')
    return redirect('view_staff_adm')


@login_required(login_url='login')
@admin_required
def remove_staff_adm(request, id):
    staff = get_object_or_404(User, id=id)
    staff.delete()
    messages.error(request, f'{staff.first_name} {staff.last_name} has been removed.')
    return redirect('view_staff_adm')


@login_required(login_url='login')
@admin_required
def chage_brnch_stf_adm(request, id):
    stf = get_object_or_404(Staff_branch, id=id)
    brn = Branches.objects.all()

    if request.method == 'POST':
        branch_id = request.POST.get('branch')
        if not branch_id:
            messages.error(request, 'Please select a branch.')
            return redirect('chage_brnch_stf_adm', id=stf.id)

        try:
            selected_branch = Branches.objects.get(id=int(branch_id))
            stf.staff_brch = selected_branch
            stf.save()
            messages.success(request, f"Branch changed to {selected_branch.branch_name} successfully.")
            return redirect('view_staff_adm')
        except Branches.DoesNotExist:
            messages.error(request, 'Selected branch does not exist.')

    return render(request, 'chage_brnch_stf_adm.html', {'stf': stf, 'brn': brn})


def login(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = auth.authenticate(username=username, password=password)
        if user is None:
            messages.success(request, 'Invalid credentials')
            return redirect('login')
        auth.login(request, user)
        if Registration.objects.filter(user=user, password=password).exists():
            logs = Registration.objects.filter(user=user, password=password)
            for value in logs:
                user_id = value.id
                usertype = value.user_role
                if usertype == 'staff':
                    bb = Registration.objects.get(id = user_id)
                    cc = Staff_branch.objects.filter(staff = bb)
                    b = 0
                    for t in cc:
                        b = int(t.id)
                    request.session['logg'] = user_id
                    request.session['staff'] = b
                    return redirect('staff_home')
                elif usertype == 'admin':
                    request.session['logg'] = user_id
                    return redirect('admin_home')
                else:
                    messages.success(request, 'Your access to the website is blocked.')
                    return redirect('login')
        else:
            messages.success(request, 'Username or password entered is incorrect')
            return redirect('login')
    else:
        return render(request, 'login.html')


def forg_pass(request):
    if request.method == 'POST':
        um = request.POST.get('username')
        b = User.objects.get(username = um)
        bb = int(b.id)
        bnb = Registration.objects.get(user = bb)
        email = "abhinandkj222@gmail.com"
        message = "Your password is "+str(bnb.password)
        emk = str(b.email)
        send_mail('Forgot Password (ACCOUNTS)', message, email, [emk], fail_silently=False)
        messages.success(request,"Password sent to your email")
        return redirect('login')
    return render(request,'forg_pass.html')


@login_required(login_url='login')
@admin_required
def admin_home(request):
    kmk = Branches.objects.all()
    return render(request,'admin_home.html',{'kmk':kmk})


@login_required(login_url='login')
@staff_required
def staff_home(request):
    gtg = Staff_branch.objects.get(id = request.session['staff'])
    kk = int(gtg.staff_brch.id)
    gtg = Branches.objects.get(id = kk)
    return render(request,'staff_home.html',{'gtg':gtg})


@login_required(login_url='login')
@admin_required
def update_pr_adm(request):
    user = request.user  # current logged-in admin
    reg = get_object_or_404(Registration, user=user)

    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Check if username already exists for another user
        if User.objects.filter(username = username).exclude(id = user.id).exists():
            messages.error(request, "Username already taken. Please try another.")
            return redirect('update_pr_adm')

        # Update username and email
        user.username = username
        user.first_name = first_name
        user.last_name = last_name
        user.email = email

        # Handle password update (optional)
        if password.strip():
            user.set_password(password)
            reg.password = password  # store plaintext (based on your existing model)
            user.save()
            reg.save()
            messages.info(request, "Password updated successfully. Please log in again.")
            return redirect('login')  # re-login required
        else:
            user.save()
            reg.save()

        messages.success(request, "Profile updated successfully!")
        return redirect('admin_home')

    return render(request, 'update_pr_adm.html', {'user': user})


@login_required(login_url='login')
@staff_required
def update_pr_staff(request):
    user = request.user  # current logged-in admin
    reg = get_object_or_404(Registration, user=user)

    if request.method == 'POST':
        password = request.POST.get('password')

        # Handle password update (optional)
        if password.strip():
            user.set_password(password)
            reg.password = password  # store plaintext (based on your existing model)
            user.save()
            reg.save()
            messages.success(request, "Password updated successfully. Please log in again!")
            return redirect('login')
        else:
            messages.success(request, "Unable to change password. Please try again!")
            return redirect('update_pr_staff')

    return render(request, 'update_pr_staff.html', {'user': user})


@login_required(login_url='login')
@admin_required
def mnge_branches_adm(request):
    kmk = Branches.objects.all()

    if request.method == 'POST':
        branch_name = request.POST.get('branch_name')
        place = request.POST.get('place')
        branch_address = request.POST.get('branch_address')
        pin_number = request.POST.get('pin_number')
        phone = request.POST.get('phone')
        gstin = request.POST.get('gstin')
        cin = request.POST.get('cin')

        if Branches.objects.filter(branch_name = branch_name).exists():
            messages.success(request, "Branch already exists")
            return redirect('mnge_branches_adm')

        # Basic validation (optional)
        if not branch_name or not place or not branch_address:
            messages.error(request, "Please fill all required fields.")
        else:
            Branches.objects.create(
                branch_name=branch_name,
                place=place,
                branch_address=branch_address,
                pin_number=pin_number,
                phone=phone,
                gstin=gstin,
                cin=cin
            )
            messages.success(request, "Branch added successfully!")
            return redirect('mnge_branches_adm')  # Refresh page after adding

    return render(request, 'mnge_branches_adm.html', {'kmk': kmk})


@login_required(login_url='login')
@admin_required
def edit_branch_adm(request, id):
    branch = get_object_or_404(Branches, id=id)

    if request.method == 'POST':
        branch.branch_name = request.POST.get('branch_name')
        branch.place = request.POST.get('place')
        branch.branch_address = request.POST.get('branch_address')
        branch.pin_number = request.POST.get('pin_number')
        branch.phone = request.POST.get('phone')
        branch.gstin = request.POST.get('gstin')
        branch.cin = request.POST.get('cin')

        branch.save()
        messages.success(request, 'Branch updated successfully!')
        return redirect('mnge_branches_adm')

    return render(request, 'edit_branch_adm.html', {'branch': branch})


@login_required(login_url='login')
@admin_required
def delete_branch_adm(request, id):
    branch = get_object_or_404(Branches, id = id)
    branch.delete()
    messages.success(request, 'Branch deleted successfully')
    return redirect('mnge_branches_adm')


@login_required(login_url='login')
@admin_required
def account_type_adm(request):
    """List all account types + create new"""
    account_types = Account_type.objects.all().order_by('id')

    if request.method == "POST":
        atype = request.POST.get("account_type")
        if atype:
            Account_type.objects.create(account_type=atype)
            messages.success(request, "Account type added successfully!")
            return redirect('account_type_adm')
        else:
            messages.warning(request, "Account type cannot be empty.")

    return render(request, "account_type_adm.html", {
        "account_types": account_types,
    })


@login_required(login_url='login')
@admin_required
def edit_account_type_adm(request, id):
    """Edit existing account type"""
    account_type = get_object_or_404(Account_type, id=id)

    if request.method == "POST":
        new_name = request.POST.get("account_type")
        if new_name:
            account_type.account_type = new_name
            account_type.save()
            messages.success(request, "Account type updated successfully!")
            return redirect('account_type_adm')
        else:
            messages.warning(request, "Account type cannot be empty.")

    return render(request, "edit_account_type_adm.html", {
        "account_type": account_type,
    })


@login_required(login_url='login')
@admin_required
def delete_account_type_adm(request, id):
    """Delete account type"""
    account_type = get_object_or_404(Account_type, id=id)
    account_type.delete()
    messages.success(request, "Account type deleted successfully!")
    return redirect('account_type_adm')


@login_required(login_url='login')
@admin_required
def accounts_adm(request, id):
    gtg = Branches.objects.get(id = id)
    request.session['branch_admin'] = int(gtg.id)
    return render(request,'accounts_adm.html',{'gtg':gtg})


@login_required(login_url='login')
@admin_required
def account_br_adm(request, id):
    """List, search, paginate, and add new Accounts"""
    gtg = Branches.objects.get(id = id)
    query = request.GET.get("q", "")
    page_number = request.GET.get("page", 1)
    per_page = request.GET.get("per_page", 10)

    accounts = Account.objects.filter(acount_brch=gtg).order_by("id")
    if query:
        accounts = accounts.filter(
            Q(name__icontains=query) |
            Q(acount_type__account_type__icontains=query)
        )

    paginator = Paginator(accounts, per_page)  # 10 per page
    page_obj = paginator.get_page(page_number)

    account_types = Account_type.objects.all()
    branches = Branches.objects.all()

    if request.method == "POST":
        name = request.POST.get("name")
        balance = request.POST.get("balance", 0)
        account_type_id = request.POST.get("acount_type")
        account_type_id = int(account_type_id)
        bb = Account_type.objects.get(id = account_type_id)

        if name and account_type_id:
            if Account.objects.filter(acount_type = bb, acount_brch = gtg,name = name).exists():
                messages.success(request, "Account already exists!")
                redd = '/account_br_adm/' + str(gtg.id)
                return redirect(redd)
            Account.objects.create(
                name=name,
                balance=balance,
                acount_type_id=account_type_id,
                acount_brch_id = gtg.id
            )
            messages.success(request, "Account added successfully!")
            redd = '/account_br_adm/'+str(gtg.id)
            return redirect(redd)
        else:
            messages.warning(request, "All fields are required.")

    context = {
        "page_obj": page_obj,
        "query": query,
        "account_types": account_types,
        "branches": branches,
        'gtg': gtg,
        "per_page": int(per_page),
    }
    return render(request, "account_br_adm.html", context)


@login_required(login_url='login')
@admin_required
def edit_account_adm(request, id):
    acc = get_object_or_404(Account, id=id)
    gbg = int(acc.id)
    if request.method == 'POST':
        name = request.POST['name']
        balance = request.POST['balance']
        acount_type_id = request.POST['acount_type']
        bb = Account_type.objects.get(id = acount_type_id)
        gtg = Branches.objects.get(id = request.session['branch_admin'])
        if Account.objects.filter(acount_type = bb, acount_brch = gtg, name=name).exclude(id = gbg).exists():
            messages.success(request, "Account already exists!")
            redd = '/account_br_adm/' + str(gtg.id)
            return redirect(redd)
        acc.name = name
        acc.balance = balance
        acc.acount_type = bb
        acc.save()
        return redirect('account_br_adm', id=acc.acount_brch.id)
    return redirect('account_br_adm', id=acc.acount_brch.id)


@login_required(login_url='login')
@admin_required
def delete_account_adm(request, id):
    account = get_object_or_404(Account, id=id)
    account.delete()
    messages.success(request, "Account deleted successfully.")
    gtg = Branches.objects.get(id = request.session['branch_admin'])
    redd = '/account_br_adm/' + str(gtg.id)
    return redirect(redd)


@login_required(login_url='login')
@staff_required
def account_br_stf(request, id):
    """List, search, paginate, and add new Accounts"""
    gtg = Branches.objects.get(id = id)
    query = request.GET.get("q", "")
    page_number = request.GET.get("page", 1)
    per_page = request.GET.get("per_page", 10)

    accounts = Account.objects.filter(acount_brch=gtg).order_by("id")
    if query:
        accounts = accounts.filter(
            Q(name__icontains=query) |
            Q(acount_type__account_type__icontains=query)
        )

    paginator = Paginator(accounts, per_page)  # 10 per page
    page_obj = paginator.get_page(page_number)

    account_types = Account_type.objects.all()
    branches = Branches.objects.all()

    if request.method == "POST":
        name = request.POST.get("name")
        balance = request.POST.get("balance", 0)
        account_type_id = request.POST.get("acount_type")
        account_type_id = int(account_type_id)
        bb = Account_type.objects.get(id = account_type_id)

        if name and account_type_id:
            if Account.objects.filter(acount_type = bb, acount_brch = gtg,name = name).exists():
                messages.success(request, "Account already exists!")
                redd = '/account_br_stf/' + str(gtg.id)
                return redirect(redd)
            Account.objects.create(
                name=name,
                balance=balance,
                acount_type_id=account_type_id,
                acount_brch_id = gtg.id
            )
            messages.success(request, "Account added successfully!")
            redd = '/account_br_stf/'+str(gtg.id)
            return redirect(redd)
        else:
            messages.warning(request, "All fields are required.")
    context = {
        "page_obj": page_obj,
        "query": query,
        "account_types": account_types,
        "branches": branches,
        'gtg': gtg,
        "per_page": int(per_page),
    }
    return render(request, "account_br_stf.html", context)


@login_required(login_url='login')
@staff_required
def edit_account_stf(request, id):
    acc = get_object_or_404(Account, id=id)
    gbg = int(acc.id)
    if request.method == 'POST':
        name = request.POST['name']
        balance = request.POST['balance']
        acount_type_id = request.POST['acount_type']
        bb = Account_type.objects.get(id = acount_type_id)
        gtg = Staff_branch.objects.get(id=request.session['staff'])
        jhj = int(gtg.staff_brch.id)
        gtg = Branches.objects.get(id = jhj)
        if Account.objects.filter(acount_type = bb, acount_brch = gtg, name=name).exclude(id = gbg).exists():
            messages.success(request, "Account already exists!")
            redd = '/account_br_stf/' + str(gtg.id)
            return redirect(redd)
        acc.name = name
        acc.balance = balance
        acc.acount_type = bb
        acc.save()
        return redirect('account_br_stf', id=acc.acount_brch.id)
    return redirect('account_br_stf', id=acc.acount_brch.id)


@login_required(login_url='login')
@staff_required
def delete_account_stf(request, id):
    account = get_object_or_404(Account, id=id)
    account.delete()
    messages.success(request, "Account deleted successfully.")
    gtg = Staff_branch.objects.get(id = request.session['staff'])
    redd = '/account_br_stf/' + str(gtg.staff_brch.id)
    return redirect(redd)


@login_required(login_url='login')
@admin_required
def transaction_br_adm(request, id):
    """List, search, paginate, add, edit, and delete Transactions"""
    branch = get_object_or_404(Branches, id=id)
    query = request.GET.get("q", "")
    page_number = request.GET.get("page", 1)

    transactions = Transaction.objects.filter(account__acount_brch=branch).order_by("-date", "-id")

    if query:
        transactions = transactions.filter(
            Q(description__icontains=query) |
            Q(account__name__icontains=query) |
            Q(account__acount_type__account_type__icontains=query)
        )

    paginator = Paginator(transactions, 10)
    page_obj = paginator.get_page(page_number)

    accounts = Account.objects.filter(acount_brch=branch)

    # ============================
    # DELETE TRANSACTION
    # ============================
    if request.method == "POST" and request.POST.get("delete_id"):
        delete_id = request.POST.get("delete_id")
        delete_mode = request.POST.get("delete_mode", "no_effect")

        transaction = get_object_or_404(Transaction, id=delete_id)

        # Apply effect if admin selected "with_effect"
        if delete_mode == "with_effect":
            if transaction.transaction_type == 'debit':
                # debit = money went out → reverse by adding back
                transaction.account.balance += transaction.amount
            elif transaction.transaction_type == 'credit':
                # credit = money came in → reverse by subtracting
                transaction.account.balance -= transaction.amount
            transaction.account.save()

        # Delete the transaction
        transaction.delete()

        if delete_mode == "with_effect":
            messages.success(request, "Transaction deleted and account balance updated!")
        else:
            messages.success(request, "Transaction deleted (no effect on account).")
        return redirect('transaction_br_adm', id=branch.id)

    # ============================
    # ADD / EDIT TRANSACTION
    # ============================
    if request.method == "POST" and not request.POST.get("delete_id"):
        transaction_id = request.POST.get("transaction_id")
        description = request.POST.get("description")
        amount = Decimal(request.POST.get("amount", 0))
        account_id = request.POST.get("account")
        transaction_type = request.POST.get("transaction_type")

        if not all([amount, account_id, transaction_type]):
            messages.warning(request, "All fields are required.")
            return redirect('transaction_br_adm', id=branch.id)

        account = get_object_or_404(Account, id=account_id)

        if transaction_id:  # EDIT EXISTING TRANSACTION
            transaction = get_object_or_404(Transaction, id=transaction_id)

            if (str(transaction.transaction_type) == str(transaction_type)) and (float(amount) == float(transaction.amount)):
                transaction.description = description
                transaction.save()
                messages.success(request, "Transaction updated successfully!")
                return redirect('transaction_br_adm', id=branch.id)

            if (str(transaction.transaction_type) == str(transaction_type)) and (float(amount) != float(transaction.amount)):
                amt = float(transaction.amount) - float(amount)
                transaction.amount = Decimal(amount)
                if (str(transaction_type) == 'debit') and (amt > 0):
                    amt = Decimal(amt)
                    account.balance -= amt
                if (str(transaction_type) == 'debit') and (amt < 0):
                    amt = abs(amt)
                    amt = Decimal(amt)
                    account.balance += amt
                if (str(transaction_type) == 'credit') and (amt > 0):
                    amt = Decimal(amt)
                    account.balance += amt
                if (str(transaction_type) == 'credit') and (amt < 0):
                    amt = abs(amt)
                    amt = Decimal(amt)
                    account.balance -= amt
                account.save()
                transaction.save()
                messages.success(request, "Transaction updated successfully!")
                return redirect('transaction_br_adm', id=branch.id)

            if (str(transaction.transaction_type) != str(transaction_type)) and (float(amount) == float(transaction.amount)):
                transaction.transaction_type = str(transaction_type)
                if str(transaction_type) == 'debit':
                    amount = abs(float(amount))
                    amount = amount + float(transaction.amount)
                    amount = Decimal(amount)
                    account.balance += amount
                if str(transaction_type) == 'credit':
                    amount = abs(float(amount))
                    amount = amount + float(transaction.amount)
                    amount = Decimal(amount)
                    account.balance -= amount
                account.save()
                transaction.save()
                messages.success(request, "Transaction updated successfully!")
                return redirect('transaction_br_adm', id=branch.id)

            if (str(transaction.transaction_type) != str(transaction_type)) and (float(amount) != float(transaction.amount)):
                ammt = float(transaction.amount)
                transaction.transaction_type = str(transaction_type)
                transaction.amount = Decimal(amount)
                if str(transaction_type) == 'debit':
                    amt = float(ammt) + float(amount)
                    amount = Decimal(amt)
                    account.balance += amount
                if str(transaction_type) == 'credit':
                    amt = float(ammt) + float(amount)
                    amount = Decimal(amt)
                    account.balance -= amount
                account.save()
                transaction.save()
                messages.success(request, "Transaction updated successfully!")
                return redirect('transaction_br_adm', id=branch.id)


        else:  # ADD NEW TRANSACTION
            new_transaction = Transaction.objects.create(
                description=description,
                amount=amount,
                account=account,
                transaction_type=transaction_type,
            )

            # Adjust balance for new transaction
            if transaction_type == 'debit':
                account.balance += amount
            elif transaction_type == 'credit':
                account.balance -= amount
            account.save()

            messages.success(request, "Transaction added successfully!")

        return redirect('transaction_br_adm', id=branch.id)


    entries = request.GET.get("entries", 10)
    from_date = request.GET.get("from_date")
    to_date = request.GET.get("to_date")

    # Apply date filters
    if from_date:
        transactions = transactions.filter(date__gte=from_date)

    if to_date:
        transactions = transactions.filter(date__lte=to_date)

    # Pagination with dynamic entries
    paginator = Paginator(transactions, entries)
    page_obj = paginator.get_page(page_number)


    # ============================
    # RENDER PAGE
    # ============================
    context = {
        "branch": branch,
        "accounts": accounts,
        "page_obj": page_obj,
        "query": query,
        "gtg": branch,
    }
    return render(request, "transaction_br_adm.html", context)


@login_required(login_url='login')
@admin_required
def transaction_rec_dwnlod_adm(request, id):
    t = Transaction.objects.get(id=id)
    branch = t.account.acount_brch  # assuming Transaction has FK: branch = models.ForeignKey(Branch)
    logo_url = request.build_absolute_uri(branch.logo.url)
    template_path = "receipt_template_adm.html"
    context = {
        "t": t,
        "branch": branch,
        "logo_url": logo_url,
    }
    template = get_template(template_path)
    html = template.render(context)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="receipt_{t.id}.pdf"'
    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse("Error generating receipt")
    return response


@login_required(login_url='login')
@staff_required
def transaction_br_stf(request, id):
    """List, search, paginate, add, edit, and delete Transactions"""
    branch = get_object_or_404(Branches, id=id)
    query = request.GET.get("q", "")
    page_number = request.GET.get("page", 1)

    transactions = Transaction.objects.filter(account__acount_brch=branch).order_by("-date", "-id")

    if query:
        transactions = transactions.filter(
            Q(description__icontains=query) |
            Q(account__name__icontains=query) |
            Q(account__acount_type__account_type__icontains=query)
        )

    paginator = Paginator(transactions, 10)
    page_obj = paginator.get_page(page_number)

    accounts = Account.objects.filter(acount_brch=branch)

    # ============================
    # DELETE TRANSACTION
    # ============================
    if request.method == "POST" and request.POST.get("delete_id"):
        delete_id = request.POST.get("delete_id")
        delete_mode = request.POST.get("delete_mode", "no_effect")

        transaction = get_object_or_404(Transaction, id=delete_id)

        # Apply effect if admin selected "with_effect"
        if delete_mode == "with_effect":
            if transaction.transaction_type == 'debit':
                # debit = money went out → reverse by adding back
                transaction.account.balance += transaction.amount
            elif transaction.transaction_type == 'credit':
                # credit = money came in → reverse by subtracting
                transaction.account.balance -= transaction.amount
            transaction.account.save()

        # Delete the transaction
        transaction.delete()

        if delete_mode == "with_effect":
            messages.success(request, "Transaction deleted and account balance updated!")
        else:
            messages.success(request, "Transaction deleted (no effect on account).")
        return redirect('transaction_br_stf', id=branch.id)

    # ============================
    # ADD / EDIT TRANSACTION
    # ============================
    if request.method == "POST" and not request.POST.get("delete_id"):
        transaction_id = request.POST.get("transaction_id")
        description = request.POST.get("description")
        amount = Decimal(request.POST.get("amount", 0))
        account_id = request.POST.get("account")
        transaction_type = request.POST.get("transaction_type")

        if not all([amount, account_id, transaction_type]):
            messages.warning(request, "All fields are required.")
            return redirect('transaction_br_stf', id=branch.id)

        account = get_object_or_404(Account, id=account_id)

        if transaction_id:  # EDIT EXISTING TRANSACTION
            transaction = get_object_or_404(Transaction, id=transaction_id)

            if (str(transaction.transaction_type) == str(transaction_type)) and (float(amount) == float(transaction.amount)):
                transaction.description = description
                transaction.save()
                messages.success(request, "Transaction updated successfully!")
                return redirect('transaction_br_stf', id=branch.id)

            if (str(transaction.transaction_type) == str(transaction_type)) and (float(amount) != float(transaction.amount)):
                amt = float(transaction.amount) - float(amount)
                transaction.amount = Decimal(amount)
                if (str(transaction_type) == 'debit') and (amt > 0):
                    amt = Decimal(amt)
                    account.balance -= amt
                if (str(transaction_type) == 'debit') and (amt < 0):
                    amt = abs(amt)
                    amt = Decimal(amt)
                    account.balance += amt
                if (str(transaction_type) == 'credit') and (amt > 0):
                    amt = Decimal(amt)
                    account.balance += amt
                if (str(transaction_type) == 'credit') and (amt < 0):
                    amt = abs(amt)
                    amt = Decimal(amt)
                    account.balance -= amt
                account.save()
                transaction.save()
                messages.success(request, "Transaction updated successfully!")
                return redirect('transaction_br_stf', id=branch.id)

            if (str(transaction.transaction_type) != str(transaction_type)) and (float(amount) == float(transaction.amount)):
                transaction.transaction_type = str(transaction_type)
                if str(transaction_type) == 'debit':
                    amount = abs(float(amount))
                    amount = amount + float(transaction.amount)
                    amount = Decimal(amount)
                    account.balance += amount
                if str(transaction_type) == 'credit':
                    amount = abs(float(amount))
                    amount = amount + float(transaction.amount)
                    amount = Decimal(amount)
                    account.balance -= amount
                account.save()
                transaction.save()
                messages.success(request, "Transaction updated successfully!")
                return redirect('transaction_br_stf', id=branch.id)

            if (str(transaction.transaction_type) != str(transaction_type)) and (float(amount) != float(transaction.amount)):
                ammt = float(transaction.amount)
                transaction.transaction_type = str(transaction_type)
                transaction.amount = Decimal(amount)
                if str(transaction_type) == 'debit':
                    amt = float(ammt) + float(amount)
                    amount = Decimal(amt)
                    account.balance += amount
                if str(transaction_type) == 'credit':
                    amt = float(ammt) + float(amount)
                    amount = Decimal(amt)
                    account.balance -= amount
                account.save()
                transaction.save()
                messages.success(request, "Transaction updated successfully!")
                return redirect('transaction_br_stf', id=branch.id)


        else:  # ADD NEW TRANSACTION
            new_transaction = Transaction.objects.create(
                description=description,
                amount=amount,
                account=account,
                transaction_type=transaction_type,
            )

            # Adjust balance for new transaction
            if transaction_type == 'debit':
                account.balance += amount
            elif transaction_type == 'credit':
                account.balance -= amount
            account.save()

            messages.success(request, "Transaction added successfully!")

        return redirect('transaction_br_stf', id=branch.id)


    entries = request.GET.get("entries", 10)
    from_date = request.GET.get("from_date")
    to_date = request.GET.get("to_date")

    # Apply date filters
    if from_date:
        transactions = transactions.filter(date__gte=from_date)

    if to_date:
        transactions = transactions.filter(date__lte=to_date)

    # Pagination with dynamic entries
    paginator = Paginator(transactions, entries)
    page_obj = paginator.get_page(page_number)


    # ============================
    # RENDER PAGE
    # ============================
    context = {
        "branch": branch,
        "accounts": accounts,
        "page_obj": page_obj,
        "query": query,
        "gtg": branch,
    }
    return render(request, "transaction_br_stf.html", context)


@login_required(login_url='login')
@staff_required
def transaction_receipt_download_staff(request, id):
    t = Transaction.objects.get(id=id)
    branch = t.account.acount_brch
    logo_url = request.build_absolute_uri(branch.logo.url)
    template_path = "receipt_template_stf.html"
    context = {
        "t": t,
        "branch": branch,
        "logo_url": logo_url,
    }

    template = get_template(template_path)
    html = template.render(context)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="receipt_{t.id}.pdf"'
    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse("Error generating receipt")
    return response


@login_required(login_url='login')
@admin_required
def ledger_br_adm(request, branch_id):
    branch = get_object_or_404(Branches, id=branch_id)

    account_id = request.GET.get("account")
    from_date = request.GET.get("from_date")
    to_date = request.GET.get("to_date")
    query = request.GET.get("q", "")
    entries = int(request.GET.get("entries", 25))

    accounts = Account.objects.filter(acount_brch=branch)

    ledger_transactions = Transaction.objects.none()
    opening_balance = Decimal("0.00")
    selected_account = None

    if account_id:
        selected_account = get_object_or_404(Account, id=account_id)

        ledger_transactions = Transaction.objects.filter(
            account=selected_account
        ).order_by("date", "id")

        # ---- DATE FILTER ----
        if from_date:
            ledger_transactions = ledger_transactions.filter(date__gte=from_date)
        if to_date:
            ledger_transactions = ledger_transactions.filter(date__lte=to_date)

        # ---- SEARCH FILTER ----
        if query:
            ledger_transactions = ledger_transactions.filter(
                Q(description__icontains=query)
            )

        # ---- OPENING BALANCE ----
        opening_balance = selected_account.balance

        # ---- RUNNING BALANCE CALC ----
        running_total = opening_balance
        calculated = []

        for t in ledger_transactions:
            if t.transaction_type == "debit":
                running_total += t.amount
            else:
                running_total -= t.amount

            calculated.append({
                "date": t.date,
                "description": t.description,
                "debit": t.amount if t.transaction_type == "debit" else "",
                "credit": t.amount if t.transaction_type == "credit" else "",
                "balance": running_total
            })

        ledger_transactions = calculated

    # PAGINATION
    paginator = Paginator(ledger_transactions, entries)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "branch": branch,
        "accounts": accounts,
        "page_obj": page_obj,
        "selected_account": selected_account,
        "opening_balance": opening_balance,
        "query": query,
        "from_date": from_date,
        "to_date": to_date,
        "entries": entries,
        "gtg":branch
    }

    return render(request, "ledger_br_adm.html", context)


@login_required(login_url='login')
@staff_required
def ledger_br_stf(request, branch_id):
    branch = get_object_or_404(Branches, id=branch_id)

    account_id = request.GET.get("account")
    from_date = request.GET.get("from_date")
    to_date = request.GET.get("to_date")
    query = request.GET.get("q", "")
    entries = int(request.GET.get("entries", 25))

    accounts = Account.objects.filter(acount_brch=branch)

    ledger_transactions = Transaction.objects.none()
    opening_balance = Decimal("0.00")
    selected_account = None

    if account_id:
        selected_account = get_object_or_404(Account, id=account_id)

        ledger_transactions = Transaction.objects.filter(
            account=selected_account
        ).order_by("date", "id")

        # ---- DATE FILTER ----
        if from_date:
            ledger_transactions = ledger_transactions.filter(date__gte=from_date)
        if to_date:
            ledger_transactions = ledger_transactions.filter(date__lte=to_date)

        # ---- SEARCH FILTER ----
        if query:
            ledger_transactions = ledger_transactions.filter(
                Q(description__icontains=query)
            )

        # ---- OPENING BALANCE ----
        opening_balance = selected_account.balance

        # ---- RUNNING BALANCE CALC ----
        running_total = opening_balance
        calculated = []

        for t in ledger_transactions:
            if t.transaction_type == "debit":
                running_total += t.amount
            else:
                running_total -= t.amount

            calculated.append({
                "date": t.date,
                "description": t.description,
                "debit": t.amount if t.transaction_type == "debit" else "",
                "credit": t.amount if t.transaction_type == "credit" else "",
                "balance": running_total
            })

        ledger_transactions = calculated

    # PAGINATION
    paginator = Paginator(ledger_transactions, entries)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "branch": branch,
        "accounts": accounts,
        "page_obj": page_obj,
        "selected_account": selected_account,
        "opening_balance": opening_balance,
        "query": query,
        "from_date": from_date,
        "to_date": to_date,
        "entries": entries,
        "gtg":branch
    }

    return render(request, "ledger_br_stf.html", context)


@login_required(login_url='login')
@admin_required
def pnl_br_adm(request, branch_id):
    branch = get_object_or_404(Branches, id=branch_id)
    income_total = 0
    expense_total = 0

    # Get all income & expense accounts
    income_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Income")
    expense_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Expense")

    income_list = []
    expense_list = []

    # ---- INCOME ----
    for acc in income_accounts:
        tr = Transaction.objects.filter(account=acc)
        total = 0
        for t in tr:
            if t.transaction_type == "debit":   # Money In
                total += t.amount
            else:
                total -= t.amount
        income_total += total
        income_list.append({"name": acc.name, "total": total})

    # ---- EXPENSE ----
    for acc in expense_accounts:
        tr = Transaction.objects.filter(account=acc)
        total = 0
        for t in tr:
            if t.transaction_type == "credit":  # Money Out
                total += t.amount
            else:
                total -= t.amount
        expense_total += total
        total = total
        expense_list.append({"name": acc.name, "total": total})

    profit = income_total - expense_total


    return render(request, "pnl_br_adm.html", {
        "income_list": income_list,
        "expense_list": expense_list,
        "income_total": income_total,
        "expense_total": expense_total,
        "profit": profit,
        "gtg":branch
    })


@login_required(login_url='login')
@staff_required
def pnl_br_stf(request, branch_id):
    branch = get_object_or_404(Branches, id=branch_id)
    income_total = 0
    expense_total = 0

    # Get all income & expense accounts
    income_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Income")
    expense_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Expense")

    income_list = []
    expense_list = []

    # ---- INCOME ----
    for acc in income_accounts:
        tr = Transaction.objects.filter(account=acc)
        total = 0
        for t in tr:
            if t.transaction_type == "debit":   # Money In
                total += t.amount
            else:
                total -= t.amount
        income_total += total
        income_list.append({"name": acc.name, "total": total})

    # ---- EXPENSE ----
    for acc in expense_accounts:
        tr = Transaction.objects.filter(account=acc)
        total = 0
        for t in tr:
            if t.transaction_type == "credit":  # Money Out
                total += t.amount
            else:
                total -= t.amount
        expense_total += total
        total = total
        expense_list.append({"name": acc.name, "total": total})

    profit = income_total - expense_total


    return render(request, "pnl_br_stf.html", {
        "income_list": income_list,
        "expense_list": expense_list,
        "income_total": income_total,
        "expense_total": expense_total,
        "profit": profit,
        "gtg":branch
    })


@login_required(login_url='login')
@admin_required
def balance_sheet_br_adm(request, branch_id):
    branch = get_object_or_404(Branches, id=branch_id)

    # Fetch accounts
    asset_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Asset")
    liability_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Liability")
    capital_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Capital")
    income_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Income")
    expense_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Expense")

    # ----------- CALCULATE PROFIT/LOSS -------------
    income_total = 0
    expense_total = 0

    # Income
    for acc in income_accounts:
        tr = Transaction.objects.filter(account=acc)
        total = 0
        for t in tr:
            if t.transaction_type == "debit":   # money in
                total += t.amount
            else:
                total -= t.amount
        income_total += total

    # Expense
    for acc in expense_accounts:
        tr = Transaction.objects.filter(account=acc)
        total = 0
        for t in tr:
            if t.transaction_type == "credit":  # money out
                total += t.amount
            else:
                total -= t.amount
        expense_total += total

    net_profit = income_total - expense_total

    # ------------------------------------------------
    #            BALANCE SHEET ACCOUNTS
    # ------------------------------------------------

    asset_list = []
    asset_total = 0

    for acc in asset_accounts:
        tr = Transaction.objects.filter(account=acc)
        balance = 0
        for t in tr:
            if t.transaction_type == "debit":
                balance += t.amount
            else:
                balance -= t.amount
        asset_total += balance
        asset_list.append({"name": acc.name, "balance": balance})

    liability_list = []
    liability_total = 0

    for acc in liability_accounts:
        tr = Transaction.objects.filter(account=acc)
        balance = 0
        for t in tr:
            if t.transaction_type == "credit":
                balance += t.amount
            else:
                balance -= t.amount
        liability_total += balance
        liability_list.append({"name": acc.name, "balance": balance})

    capital_list = []
    capital_total = 0

    for acc in capital_accounts:
        tr = Transaction.objects.filter(account=acc)
        balance = 0
        for t in tr:
            if t.transaction_type == "credit":
                balance += t.amount
            else:
                balance -= t.amount
        capital_total += balance
        capital_list.append({"name": acc.name, "balance": balance})

    # Add profit/loss to capital
    capital_total += net_profit

    total_liabilities_and_capital = liability_total + capital_total

    return render(request, "balance_sheet_br_adm.html", {
        "asset_list": asset_list,
        "liability_list": liability_list,
        "capital_list": capital_list,
        "asset_total": asset_total,
        "liability_total": liability_total,
        "capital_total": capital_total,
        "net_profit": net_profit,
        "total_liabilities_and_capital": total_liabilities_and_capital,
        "gtg": branch,
    })


@login_required(login_url='login')
@staff_required
def balance_sheet_br_stf(request, branch_id):
    branch = get_object_or_404(Branches, id=branch_id)

    # Fetch accounts
    asset_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Asset")
    liability_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Liability")
    capital_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Capital")
    income_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Income")
    expense_accounts = Account.objects.filter(acount_brch=branch_id, acount_type__account_type="Expense")

    # ----------- CALCULATE PROFIT/LOSS -------------
    income_total = 0
    expense_total = 0

    # Income
    for acc in income_accounts:
        tr = Transaction.objects.filter(account=acc)
        total = 0
        for t in tr:
            if t.transaction_type == "debit":   # money in
                total += t.amount
            else:
                total -= t.amount
        income_total += total

    # Expense
    for acc in expense_accounts:
        tr = Transaction.objects.filter(account=acc)
        total = 0
        for t in tr:
            if t.transaction_type == "credit":  # money out
                total += t.amount
            else:
                total -= t.amount
        expense_total += total

    net_profit = income_total - expense_total

    # ------------------------------------------------
    #            BALANCE SHEET ACCOUNTS
    # ------------------------------------------------

    asset_list = []
    asset_total = 0

    for acc in asset_accounts:
        tr = Transaction.objects.filter(account=acc)
        balance = 0
        for t in tr:
            if t.transaction_type == "debit":
                balance += t.amount
            else:
                balance -= t.amount
        asset_total += balance
        asset_list.append({"name": acc.name, "balance": balance})

    liability_list = []
    liability_total = 0

    for acc in liability_accounts:
        tr = Transaction.objects.filter(account=acc)
        balance = 0
        for t in tr:
            if t.transaction_type == "credit":
                balance += t.amount
            else:
                balance -= t.amount
        liability_total += balance
        liability_list.append({"name": acc.name, "balance": balance})

    capital_list = []
    capital_total = 0

    for acc in capital_accounts:
        tr = Transaction.objects.filter(account=acc)
        balance = 0
        for t in tr:
            if t.transaction_type == "credit":
                balance += t.amount
            else:
                balance -= t.amount
        capital_total += balance
        capital_list.append({"name": acc.name, "balance": balance})

    # Add profit/loss to capital
    capital_total += net_profit

    total_liabilities_and_capital = liability_total + capital_total

    return render(request, "balance_sheet_br_stf.html", {
        "asset_list": asset_list,
        "liability_list": liability_list,
        "capital_list": capital_list,
        "asset_total": asset_total,
        "liability_total": liability_total,
        "capital_total": capital_total,
        "net_profit": net_profit,
        "total_liabilities_and_capital": total_liabilities_and_capital,
        "gtg": branch,
    })


@login_required(login_url='login')
@admin_required
def logo_br_adm(request, id):
    branch = get_object_or_404(Branches, id=id)

    if request.method == "POST":
        # Delete logo
        if "delete_logo" in request.POST:
            if branch.logo:
                branch.logo.delete(save=True)
                messages.success(request, "Logo removed successfully.")
            else:
                messages.warning(request, "Branch does not have a logo.")
            return redirect("logo_br_adm", id=id)

        # Upload / Update logo
        logo_file = request.FILES.get("logo")
        if logo_file:
            branch.logo = logo_file
            branch.save()
            messages.success(request, "Logo uploaded successfully!")
        else:
            messages.warning(request, "Please choose an image file.")

        return redirect("logo_br_adm", id=id)

    return render(request, "logo_br_adm.html", {"branch": branch, "gtg": branch})


@login_required(login_url='login')
def logout(request):
    auth.logout(request)
    request.session.flush()
    return redirect('login')