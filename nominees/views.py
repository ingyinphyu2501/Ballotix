from unicodedata import category

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import Group
from django.db.models import Count, Max, Q
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404

from events.models import Event
from categories.models import Category
from nominees.models import Nominee
from events.models import EventNominee
from voting.models import Vote


# Create your views here.
@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_nominees(request):
    nominees = Nominee.objects.filter(creator=request.user).order_by('-created_at')

    search_key = request.GET.get('searchKey')
    if search_key:
        nominees = nominees.filter(Q(name__icontains=search_key) )

    return render(request, 'admin/nominee/list.html', {'nominees': nominees})

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_nominees_create(request):
    if request.method=="POST":
        image=request.FILES.get('image')
        name=request.POST.get('name')
        description=request.POST.get('description')

        Nominee.objects.create(
            image=image,
            name=name,
            description=description,
            creator=request.user
        )

        return redirect('admin_nominees')

    return render(request, 'admin/nominee/list.html')

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_nominees_update(request, id):
    nominee = Nominee.objects.get(id=id)

    if request.method == "POST":
        nominee.name = request.POST.get('name')
        nominee.description = request.POST.get('description')

        if request.FILES.get('image'):
            nominee.image = request.FILES.get('image')

        nominee.save()
        return redirect('admin_nominees')

    return render(request, 'admin/nominee/update.html',{'nominee':nominee})

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_nominees_delete(request, id):
    Nominee.objects.get(id=id).delete()
    return redirect('admin_nominees')

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_nominees_add_nominee(request):
    events = Event.objects.exclude(approval_status='rejected').filter(creator=request.user)
    nominees = Nominee.objects.filter(creator=request.user)

    event_nominees = EventNominee.objects.select_related(
        'event', 'category', 'nominee'
    ).filter(
        event__creator=request.user,
        nominee__creator=request.user
    ).order_by('-created_at')

    search_key = request.GET.get('searchKey')
    if search_key:
        event_nominees = event_nominees.filter(
            Q(nominee__name__icontains=search_key) |
            Q(category__name__icontains=search_key) |
            Q(event__title__icontains=search_key)
        )

    return render(request, 'admin/nominee/add-nominee.html', {
        'events': events,
        'nominees': nominees,
        'event_nominees': event_nominees,
    })

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_nominees_add_nominee_create(request):
    if request.method == "POST":
        event = get_object_or_404(Event, id=request.POST.get('eventId'))
        category = get_object_or_404(Category, id=request.POST.get('categoryId'), event=event)
        nominee = get_object_or_404(Nominee, id=request.POST.get('nomineeId'))

        event_nominee, created = EventNominee.objects.get_or_create(
            event=event,
            category=category,
            nominee=nominee
        )

        if not created:
            messages.error(request, "This nominee is already in that category for this event.")

        return redirect('admin_nominees_add_nominee')

    return render(request, 'admin/nominee/add-nominee.html')

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_nominees_add_nominee_update(request, id):
    event_nominee = get_object_or_404(EventNominee, id=id)
    categories = Category.objects.filter(event=event_nominee.event)
    nominees = Nominee.objects.all()
    events = Event.objects.all()

    if request.method == "POST":
        event = get_object_or_404(Event, id=request.POST.get('eventId'))
        category = get_object_or_404(Category, id=request.POST.get('categoryId'))
        nominee = get_object_or_404(Nominee, id=request.POST.get('nomineeId'))

        exists = EventNominee.objects.filter(
            event=event,
            category=category,
            nominee=nominee
        ).exclude(id=event_nominee.id).exists()

        if exists:
            messages.error(request, "This nominee is already in that category for this event.")
        else:
            event_nominee.category = category
            event_nominee.nominee = nominee
            event_nominee.save()
            return redirect('admin_nominees_add_nominee')

    return render(request, 'admin/nominee/update-add-nominee.html', {
        'event_nominee': event_nominee,
        'events': events,
        'categories': categories,
        'nominees': nominees,
    })

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def admin_nominees_add_nominee_delete(request, id):
    event_nominee = EventNominee.objects.get(id=id)
    event_nominee.delete()
    return redirect('admin_nominees_add_nominee')

@login_required
@user_passes_test(lambda u: Group.objects.get(name='Admin') in u.groups.all())
def get_categories_by_event(request, id):
    categories = Category.objects.filter(event_id=id).values('id', 'name')
    return JsonResponse(list(categories), safe=False)

@login_required
@user_passes_test(lambda u: Group.objects.get(name='User') in u.groups.all())
def user_nominees(request):
    event = Event.objects.filter(status='live').first()

    if not event:
        return redirect("user_home")

    categories = Category.objects.filter(event=event)

    category_id = request.GET.get('category')
    if category_id:
        selected_category = get_object_or_404(Category, id=category_id)
    else:
        selected_category = categories.first()

    nominees = EventNominee.objects.filter(
        event=event,
        category=selected_category
    ).select_related('nominee').annotate(
        vote_count=Count('vote')
    )

    sorting_type = request.GET.get('sortingType', 'vote')
    if sorting_type == 'name':
        nominees = nominees.order_by('nominee__name')
    else:
        nominees = nominees.order_by('-vote_count')

    total_votes = Vote.objects.filter(event=event).count()

    total_votes_by_category = Vote.objects.filter(
        event=event,
        category=selected_category
    ).count()

    for n in nominees:
        n.percentage = (n.vote_count / total_votes_by_category * 100) if total_votes_by_category > 0 else 0

    last_vote_time = Vote.objects.filter(
        event=event,
        category=selected_category
    ).aggregate(last=Max('created_at'))['last']

    return render(request, 'user/nominee/list.html', {
        'event': event,
        'categories': categories,
        'selected_category': selected_category,
        'nominees': nominees,
        'total_votes': total_votes,
        'last_vote_time': last_vote_time,
        'sorting_type': sorting_type,
    })
