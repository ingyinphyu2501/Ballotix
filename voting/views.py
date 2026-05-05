from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import Group
from django.db.models import Count, Max
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone

from events.models import Event
from events.models import EventNominee
from categories.models import Category
from voting.models import Vote

from accounts.utils import is_admin_or_superadmin

from accounts.utils import is_superadmin, is_admin


# Create your views here.
@login_required
@user_passes_test(is_admin_or_superadmin)
def admin_voting_result(request):
    if is_superadmin:
        event = Event.objects.filter(status='live', approval_status='approved').first()
    elif is_admin:
        event = Event.objects.filter(status='live', approval_status='approved', creator=request.user).first()

    categories = Category.objects.filter(event=event)

    nominees = EventNominee.objects.filter(
        event=event,
    ).select_related(
        'nominee', 'event', 'category',
    ).annotate(
        vote_count=Count('vote')
    ).order_by('-vote_count')

    category_id = request.GET.get('category')
    selected_category = None
    if category_id:
        selected_category = get_object_or_404(Category, id=category_id)
        nominees = nominees.filter(category=selected_category)

    last_vote_time = Vote.objects.filter(
        event=event,
    ).aggregate(last=Max('created_at'))['last']

    return render(request, 'admin/voting/result.html', {
        'event': event,
        'categories': categories,
        'selected_category': selected_category,
        'nominees': nominees,
        'last_vote_time': last_vote_time,
    })

@login_required
@user_passes_test(lambda u: Group.objects.get(name='User') in u.groups.all())
def user_voting(request):
    event = Event.objects.filter(status='live').first()

    if not event or event.end_time <= timezone.now():
        return redirect("user_home")

    categories = Category.objects.filter(event=event)

    category_id = request.GET.get('category')
    if category_id:
        selected_category = get_object_or_404(Category, id=category_id)
    else:
        selected_category = categories.first()

    event_nominees = EventNominee.objects.select_related(
        'nominee', 'category'
    ).filter(event=event, category=selected_category)

    return render(request, 'user/voting/voting.html', {
        'event': event,
        'categories': categories,
        'selected_category': selected_category,
        'event_nominees': event_nominees
    })

@login_required
@user_passes_test(is_admin_or_superadmin)
def admin_voting_result_details(request, id):
    event_nominee = get_object_or_404(EventNominee, id=id)
    vote_count = Vote.objects.filter(event_nominee=event_nominee).count()
    votes = Vote.objects.filter(event_nominee=event_nominee).select_related('user').order_by('-created_at')

    return render(request, 'admin/voting/details.html', {
        'event_nominee': event_nominee,
        'vote_count': vote_count,
        'votes': votes,
    })


@login_required
@user_passes_test(lambda u: Group.objects.get(name='User') in u.groups.all())
def user_voting_create(request):
    if request.method == 'POST':
        user = request.user
        category_id = request.POST.get('categoryId')
        nominee_id = request.POST.get('nomineeId')

        category = get_object_or_404(Category, id=category_id)
        event_nominee = get_object_or_404(
            EventNominee,
            id=nominee_id,
            category=category
        )
        event = category.event

        already_voted = Vote.objects.filter(
            user=user,
            event=event,
            category=category
        ).exists()

        if already_voted:
            messages.error(request, f"You have already voted for {category.name} category.")
            return redirect(f"{reverse('user_voting')}?category={category.id}")


        vote = Vote.objects.create(
            user=user,
            event=event,
            category=category,
            event_nominee=event_nominee
        )

        return redirect('user_voting_certificate', id=vote.id)

    return redirect('user_voting')

