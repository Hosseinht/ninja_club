from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from ninja.files import UploadedFile

from .exceptions import ClubCreationError, InvalidCategoryError, OwnerAlreadyHasClubError
from .models import Club, ClubCategory

User = get_user_model()


def create_new_club(club_data: dict, user: User) -> Club:
    """
    Creates a new club in the database, handling categories and logo.
    """
    category_ids = club_data.pop("category_ids", [])

    try:
        with transaction.atomic():
            # Check if the user already owns a club (due to UniqueConstraint)
            if Club.objects.filter(owner=user).exists():
                raise OwnerAlreadyHasClubError()

            # Create the club instance
            new_club = Club.objects.create(**club_data, owner=user)

            # Handle categories
            if category_ids:
                valid_categories = []
                for cat_id in category_ids:
                    try:
                        category = ClubCategory.objects.get(id=cat_id)
                        valid_categories.append(category)
                    except ClubCategory.DoesNotExist:
                        # Or collect all invalid IDs and raise a single error
                        raise InvalidCategoryError(f"Category with ID {cat_id} not found.")

                if len(valid_categories) != len(set(category_ids)):  # Check if all provided IDs were found
                    # This check might be redundant if the loop above raises for any single missing ID
                    raise InvalidCategoryError("One or more category IDs are invalid or duplicates were provided.")

                new_club.categories.set(valid_categories)  # Use set() for M2M fields

            new_club.save()  # Ensure all changes, including logo and M2M, are saved

        return new_club
    except IntegrityError as e:
        # This could be triggered by the unique_owner_club constraint if the pre-check fails
        # or other database integrity issues.
        if "unique_owner_club" in str(e).lower():
            raise OwnerAlreadyHasClubError()
        # Log the original error for debugging
        # logger.error(f"Database integrity error during club creation: {e}")
        raise ClubCreationError(f"Failed to create club due to a database issue: {e}")
    except Exception as e:  # Catch any other unexpected errors
        # Log the original error
        # logger.error(f"Unexpected error during club creation: {e}")
        if isinstance(e, (InvalidCategoryError, OwnerAlreadyHasClubError)):
            raise  # Re-raise already specific exceptions
        raise ClubCreationError(f"An unexpected error occurred: {e}")
