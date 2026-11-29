from django.utils.text import slugify

from apps.blog.models import Post

DEFAULT_POST_SLUG = "post"
FIRST_SLUG_SUFFIX = 2


def get_unique_post_slug(title: str) -> str:
    """Generate a unique slug for a post."""

    slug_max_length: int = (
        Post._meta.get_field("slug").max_length
    )

    base_slug: str = slugify(title)[
        :slug_max_length
    ].strip("-")

    base_slug = base_slug or DEFAULT_POST_SLUG

    slug: str = base_slug
    suffix: int = FIRST_SLUG_SUFFIX

    while Post.objects.filter(slug=slug).exists():
        suffix_text: str = f"-{suffix}"

        slug = (
            f"{base_slug[:slug_max_length - len(suffix_text)]}"
            f"{suffix_text}"
        )

        suffix += 1

    return slug