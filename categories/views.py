from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import Group
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from events.models import Event

from categories.models import Category


# Create your views here.
@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_categories(request):
    events = Event.objects.exclude(approval_status='rejected').filter(creator=request.user)
    categories = Category.objects.select_related('event').filter(event__creator=request.user)


    search_key = request.GET.get('searchKey')
    if search_key:
        categories = categories.filter(
            Q(name__icontains=search_key) |
            Q(event__title__icontains=search_key)
        )

    return render(request, 'admin/category/list.html', {
        'events': events,
        'categories': categories,
    })

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_categories_create(request):
    if request.method == 'POST':
        event = get_object_or_404(Event, id=request.POST.get('eventId'))
        name = request.POST.get('categoryName')

        if Category.objects.filter(name=name).exists():
            messages.error(request, "Category name already taken.")
            return redirect('admin_categories_create')

        Category.objects.create(
            event = event,
            name = name
        )
        return redirect('admin_categories')

    return render(request, 'admin/category/list.html')

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_categories_update(request, id):
    events = Event.objects.all()
    category = Category.objects.get(id=id)

    if request.method == 'POST':
        name = request.POST.get('categoryName')

        exists = Category.objects.filter(
            event=category.event,
            name = name
        ).exclude(id=category.id).exists()

        if exists:
            messages.error(request, "Category name already taken.")
        else:
            category.name = name
            category.save()
            return redirect('admin_categories')

    return render(request, 'admin/category/update.html', {
        'events' : events ,
        'category': category,
    })

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_categories_delete(request, id):
    Category.objects.get(id=id).delete()
    return redirect('admin_categories')


