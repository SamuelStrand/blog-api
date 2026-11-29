from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from apps.blog.models import Comment


@shared_task
def send_new_comment_email(comment_id: int) -> None:
    """Send an email to the post author."""

    comment: Comment | None = (
        Comment.objects.select_related(
            "post__author",
            "author",
        ).filter(
            pk=comment_id,
        ).first()
    )

    if not comment:
        return

    if comment.author_id == comment.post.author_id:
        return

    author_name: str = (
        f"{comment.author.first_name} "
        f"{comment.author.last_name}"
    )

    subject: str = (
        f'New comment on "{comment.post.title}"'
    )

    message: str = (
        f"{author_name} commented:\n\n"
        f"{comment.body}"
    )

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[
            comment.post.author.email,
        ],
        fail_silently=False,
    )
