import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .services import ask_agent


@login_required
@require_POST
def ask(request):
    try:
        body = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'reply': "Sorry, I didn't understand that request."}, status=400)

    message = (body.get('message') or '').strip()
    if not message:
        return JsonResponse({'reply': 'Please type a question first.'}, status=400)

    reply = ask_agent(request.user, message)
    return JsonResponse({'reply': reply})
