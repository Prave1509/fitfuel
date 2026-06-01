def cart_count(request):
    if request.user.is_authenticated and request.user.is_customer():
        try:
            return {'cart_count': request.user.cart.get_item_count()}
        except Exception:
            return {'cart_count': 0}
    return {'cart_count': 0}
