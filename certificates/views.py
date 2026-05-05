import random
import string

from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import Group
from django.shortcuts import render, get_object_or_404

from certificates.models import Certificate
from voting.models import Vote


# Create your views here.
@login_required
@user_passes_test(lambda u: Group.objects.get(name='User') in u.groups.all())
def user_voting_certificate(request, id):
    vote = get_object_or_404(Vote, id=id, user=request.user)

    certificate, created = Certificate.objects.get_or_create(
        vote=vote,
        defaults={
            'certificate_code': 'Ballotix' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
        }
    )

    return render(request, 'user/certificate/certificate.html', {
        'vote': vote,
        'certificate': certificate,
    })

