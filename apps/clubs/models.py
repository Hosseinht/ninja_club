from django.contrib.auth import get_user_model
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField

from apps.core.models import TimeStampedModel

User = get_user_model()


class ClubCategory(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Club Category"
        verbose_name_plural = "Club Categories"


class Club(TimeStampedModel):
    class DaysOfTheWeek(models.TextChoices):
        MONDAY = "Monday", "Monday"
        TUESDAY = "Tuesday", "Tuesday"
        WEDNESDAY = "Wednesday", "Wednesday"
        THURSDAY = "Thursday", "Thursday"
        FRIDAY = "Friday", "Friday"
        SATURDAY = "Saturday", "Saturday"
        SUNDAY = "Sunday", "Sunday"

    class NumberOfMembers(models.TextChoices):
        ONE_TO_TEN = "1-10", "1-10 members"
        ELEVEN_TO_THIRTY = "11-30", "11-30 members"
        THIRTY_ONE_TO_FIFTY = "31-50", "31-50 members"
        FIFTY_ONE_TO_HUNDRED = "51-100", "51-100 members"
        HUNDRED_PLUS = "100+", "100+ members"

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="club")
    name = models.CharField(max_length=50)
    phone_number = PhoneNumberField(region="US", blank=True, null=True)
    short_description = models.CharField(max_length=100)
    description = models.TextField()
    meeting_day = models.CharField(
        max_length=9,
        choices=DaysOfTheWeek.choices,
        blank=True,
        null=True,
    )
    meeting_time = models.TimeField(blank=True, null=True)
    address = models.CharField(max_length=100, blank=True, null=True)
    logo = models.ImageField(upload_to="club/logo/", blank=True, null=True)
    number_of_members = models.CharField(
        max_length=10,
        choices=NumberOfMembers.choices,
        default=NumberOfMembers.ONE_TO_TEN,
        blank=True,
        null=True,
    )

    website_link = models.CharField(max_length=100, blank=True, null=True)
    facebook_link = models.CharField(max_length=100, blank=True, null=True)
    youtube_link = models.CharField(max_length=100, blank=True, null=True)
    x_link = models.CharField(max_length=100, blank=True, null=True)
    instagram_link = models.CharField(max_length=100, blank=True, null=True)
    other_link = models.CharField(max_length=100, blank=True, null=True)

    categories = models.ManyToManyField(
        ClubCategory,
        through="ClubCategoryRelation",
        related_name="clubs",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["owner"], name="unique_owner_club"),
        ]

    def __str__(self):
        return self.name


class ClubCategoryRelation(TimeStampedModel):
    club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
    )
    category = models.ForeignKey(
        ClubCategory,
        on_delete=models.CASCADE,
    )

    class Meta:
        unique_together = ["club", "category"]


class ClubImage(TimeStampedModel):
    club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.ImageField(upload_to="club_images/")
    caption = models.CharField(max_length=255, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "created_at"]
