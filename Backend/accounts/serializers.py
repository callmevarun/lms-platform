from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    """
    Public signup endpoint's serializer. Deliberately does NOT allow
    "ADMIN" as a self-selected role -- letting anyone register
    themselves as an admin over a public API would be a real security
    hole, not a hypothetical one. Admin accounts are created via
    createsuperuser or promoted manually by an existing admin, never
    through this endpoint.
    """
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ["username", "email", "password", "role"]

    def validate_role(self, value):
        if value == "ADMIN":
            raise serializers.ValidationError(
                "You cannot self-register as an admin. Admin accounts are created separately."
            )
        return value

    def create(self, validated_data):
        # create_user (not create()/save()) is essential here -- it's
        # what actually hashes the password before storing it. Calling
        # User.objects.create() directly would store the raw plaintext
        # password, since a plain .save() has no special handling for it.
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
            role=validated_data.get("role", "STUDENT"),
        )


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Extends the default login serializer in two places, for two
    different consumers of the same information:

    1. get_token() embeds role/username directly INSIDE the JWT's own
       payload. This means the frontend can decode the access token
       locally (e.g. after a page refresh, before any API call has
       happened) and already know the user's role -- no extra request.

    2. validate() adds a plain "user" object to the raw JSON response
       returned at login. This is for the very first moment after
       login, when the frontend hasn't necessarily wired up JWT
       decoding yet -- it can just read response.data.user.role
       directly, in plain JSON, like any other API response.
    """

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["username"] = user.username
        return token

    def validate(self, attrs):
        data = super().validate(attrs)

        # self.user is set by the parent class's validate() once the
        # username/password have already been checked -- by this point
        # login has genuinely succeeded.
        enrolled_course_ids = list(
            self.user.enrollments.values_list("course_id", flat=True)
        )

        data["user"] = {
            "id": self.user.id,
            "username": self.user.username,
            "email": self.user.email,
            "role": self.user.role,
            "enrolled_course_ids": enrolled_course_ids,
        }
        return data