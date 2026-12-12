from .data import DEPARTMENTS


def departments_menu(request):
    return {'departments_menu': list(DEPARTMENTS.items())}
