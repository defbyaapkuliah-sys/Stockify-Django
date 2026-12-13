from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction, IntegrityError
from django.db.models import Sum, F, Q
from django.db.models.deletion import ProtectedError
from django.http import HttpResponse
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Product, Category, Supplier, Movement
from .forms import ProductForm, CategoryForm, SupplierForm, MovementForm, OpnameForm

def role(user):
    if user.is_superuser: return 'Admin'
    for name in ('Admin','Petugas Gudang','Manajer'):
        if user.groups.filter(name=name).exists(): return name
    return 'Pengguna'

def allowed(*roles):
    def decorate(fn):
        @login_required
        @wraps(fn)
        def wrapped(request,*args,**kwargs):
            if role(request.user) not in roles: raise PermissionDenied
            return fn(request,*args,**kwargs)
        return wrapped
    return decorate

def page(request, template, **context):
    return render(request,template,{'role':role(request.user),**context})

@login_required
def dashboard(request):
    all_products=Product.objects.all()
    q=request.GET.get('q','').strip()
    products=all_products.select_related('category','supplier')
    if q: products=products.filter(Q(name__icontains=q)|Q(code__icontains=q))
    approved=Movement.objects.filter(status='APPROVED')
    incoming=approved.filter(kind='IN').aggregate(n=Sum('quantity'))['n'] or 0
    outgoing=approved.filter(kind='OUT').aggregate(n=Sum('quantity'))['n'] or 0
    return page(request,'dashboard.html',products=products,q=q,total_products=all_products.count(),total_stock=all_products.aggregate(n=Sum('stock'))['n'] or 0,total_suppliers=Supplier.objects.count(),low_stock=all_products.filter(stock__lte=F('minimum_stock')).count(),incoming=incoming,outgoing=outgoing,bar_in=100*incoming/max(incoming,outgoing,1),bar_out=100*outgoing/max(incoming,outgoing,1),pending=Movement.objects.filter(status='PENDING').count())

@allowed('Admin','Petugas Gudang','Manajer')
def history(request):
    rows=Movement.objects.select_related('product','created_by','approved_by')
    kind=request.GET.get('kind','')
    if kind in ('IN','OUT','ADJ'): rows=rows.filter(kind=kind)
    return page(request,'history.html',rows=rows,title='Riwayat transaksi')

@allowed('Admin','Petugas Gudang')
def movement(request,kind):
    if kind not in ('IN','OUT','ADJ'): raise PermissionDenied
    form=(OpnameForm if kind=='ADJ' else MovementForm)(request.POST or None)
    if request.method=='POST' and form.is_valid():
        with transaction.atomic():
            product=Product.objects.select_for_update().get(pk=form.cleaned_data['product'].pk)
            qty=form.cleaned_data['quantity']
            if kind=='OUT' and qty>product.stock:
                form.add_error('quantity','Stok tidak mencukupi.')
            else:
                delta=qty if kind=='IN' else qty-product.stock if kind=='ADJ' else 0
                if kind!='OUT' and delta:
                    # Conditional update also protects against stale stock on SQLite.
                    if not Product.objects.filter(pk=product.pk,stock=product.stock).update(stock=F('stock')+delta):
                        form.add_error(None,'Stok berubah. Ulangi transaksi.')
                        return page(request,'form.html',form=form,title={'IN':'Barang masuk','OUT':'Pengajuan barang keluar','ADJ':'Stock opname'}[kind])
                Movement.objects.create(product=product,kind=kind,quantity=qty,status='PENDING' if kind=='OUT' else 'APPROVED',note=form.cleaned_data['note'],created_by=request.user,approved_by=None if kind=='OUT' else request.user,decided_at=None if kind=='OUT' else timezone.now(),delta=delta)
                messages.success(request,'Transaksi berhasil dicatat.' if kind!='OUT' else 'Pengajuan menunggu persetujuan manajer.')
                return redirect('history')
    return page(request,'form.html',form=form,title={'IN':'Barang masuk','OUT':'Pengajuan barang keluar','ADJ':'Stock opname'}[kind])

@allowed('Manajer')
def approvals(request):
    return page(request,'history.html',rows=Movement.objects.filter(kind='OUT',status='PENDING').select_related('product','created_by'),title='Persetujuan pengeluaran',approval=True)

@allowed('Manajer')
@require_POST
def decide(request,pk,action):
    if action not in ('approve','reject'): raise PermissionDenied
    with transaction.atomic():
        m=get_object_or_404(Movement.objects.select_for_update(),pk=pk,kind='OUT')
        if m.status!='PENDING':
            messages.error(request,'Pengajuan sudah diproses.'); return redirect('approvals')
        if action=='approve':
            if not Product.objects.filter(pk=m.product_id,stock__gte=m.quantity).update(stock=F('stock')-m.quantity):
                messages.error(request,'Stok tidak mencukupi. Pengajuan tetap menunggu.'); return redirect('approvals')
        changed=Movement.objects.filter(pk=pk,status='PENDING').update(status='APPROVED' if action=='approve' else 'REJECTED',approved_by=request.user,decided_at=timezone.now(),delta=-m.quantity if action=='approve' else 0)
        if not changed:
            transaction.set_rollback(True)
            messages.error(request,'Pengajuan sudah diproses.'); return redirect('approvals')
    messages.success(request,'Keputusan berhasil disimpan.')
    return redirect('approvals')

MASTER={'product':(Product,ProductForm,'Barang'),'category':(Category,CategoryForm,'Kategori'),'supplier':(Supplier,SupplierForm,'Supplier')}
@allowed('Admin','Petugas Gudang')
def master(request,kind,pk=None):
    if kind not in MASTER or (kind!='product' and role(request.user)!='Admin'): raise PermissionDenied
    model,Form,title=MASTER[kind]
    obj=get_object_or_404(model,pk=pk) if pk else None
    if request.method=='POST' or pk or request.GET.get('add'):
        form=Form(request.POST or None,request.FILES or None,instance=obj)
        if request.method=='POST' and form.is_valid():
            if kind=='product' and obj:
                saved=form.save(commit=False)
                saved.save(update_fields=list(form.fields))
            else: form.save()
            messages.success(request,'Data tersimpan.'); return redirect('master',kind=kind)
        return page(request,'form.html',form=form,title=('Edit ' if obj else 'Tambah ')+title)
    return page(request,'master.html',rows=model.objects.all(),kind=kind,title=title)

@allowed('Admin')
@require_POST
def delete(request,kind,pk):
    if kind not in MASTER: raise PermissionDenied
    obj=get_object_or_404(MASTER[kind][0],pk=pk)
    try:
        if kind=='product' and obj.stock: messages.error(request,'Barang masih memiliki stok.'); return redirect('master',kind=kind)
        obj.delete(); messages.success(request,'Data dihapus.')
    except ProtectedError: messages.error(request,'Data masih digunakan dan tidak dapat dihapus.')
    return redirect('master',kind=kind)

@allowed('Admin','Manajer')
def reports(request,fmt=''):
    rows=list(Product.objects.select_related('category','supplier').order_by('code'))
    if fmt=='xlsx':
        from openpyxl import Workbook
        from io import BytesIO
        w=Workbook(); s=w.active; s.title='Persediaan'; s.append(['Kode','Barang','Kategori','Stok','Harga','Status'])
        for x in rows: s.append([x.code,x.name,str(x.category),x.stock,float(x.price),x.status])
        h=w.create_sheet('Transaksi'); h.append(['Tanggal','Barang','Jenis','Jumlah','Status','Perubahan'])
        for m in Movement.objects.select_related('product'): h.append([timezone.localtime(m.created_at).strftime('%d/%m/%Y %H:%M'),m.product.name,m.get_kind_display(),m.quantity,m.get_status_display(),m.delta])
        
        for sheet in w:
            for row in sheet.iter_rows():
                for cell in row:
                    if cell.data_type == "f": cell.data_type = "s"
        b=BytesIO(); w.save(b); response=HttpResponse(b.getvalue(),content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    elif fmt=='pdf':
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors
        from xml.sax.saxutils import escape
        from io import BytesIO
        b=BytesIO(); styles=getSampleStyleSheet(); data=[['Kode','Barang','Stok','Status']]+[[Paragraph(escape(x.code),styles['BodyText']),Paragraph(escape(x.name),styles['BodyText']),str(x.stock),x.status] for x in rows]
        t=Table(data,colWidths=[90,240,55,90],repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.lightblue),('GRID',(0,0),(-1,-1),.5,colors.grey)])); SimpleDocTemplate(b).build([Paragraph('Stockify - Laporan Persediaan',styles['Title']),Spacer(1,12),t]); response=HttpResponse(b.getvalue(),content_type='application/pdf')
    elif not fmt: return page(request,'reports.html',rows=rows,title='Laporan persediaan')
    else: raise PermissionDenied
    response['Content-Disposition']=f'attachment; filename="Stockify-Laporan.{fmt}"'; return response
