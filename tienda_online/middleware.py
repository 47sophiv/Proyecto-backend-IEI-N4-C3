from django.shortcuts import render


class Generic404Middleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code == 404:
            return render(
                request,
                '404.html',
                {
                    'titulo_error': 'Página no encontrada',
                    'mensaje_error': 'El recurso solicitado no existe o fue movido.',
                },
                status=404,
            )
        return response
