from django.core.mail import send_mail
from django.tasks import task

from .models import Order

@task
def send_order_confirmation(order_id):
    # Tasks receive the order id not the order itself
    order = (
        Order.objects.select_related("customer")
        .prefetch_related("tickets__tier__event")
        .get(pk=order_id)
    )

    if not order.customer.email:
        return

    lines = [f"{ticket.tier.event.name}: {ticket.tier.name} (${ticket.tier.price})"
              for ticket in order.tickets.all()]

    message = (
        f"Hi {order.customer.first_name},\n\n"
        f"Thanks for your order! Here are your tickets:\n\n"
        + "\n".join(lines)
        + f"\n\nTotal: ${order.total_price}\n"
    )

    send_mail(
        subject=f"TicketMono order ${order.pk} confirmed",
        message=message,
        from_email=None,
        recipient_list=[order.customer.email]
    )