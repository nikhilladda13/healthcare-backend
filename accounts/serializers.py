from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "name", "email", "date_joined")
        read_only_fields = fields


class RegisterSerializer(serializers.ModelSerializer):
    # write_only: accepted in the request but never sent back in a response
    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    class Meta:
        model = User
        fields = ("id", "name", "email", "password")

    def validate_email(self, value):
        value = value.lower().strip()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Name cannot be blank.")
        return value

    def validate(self, attrs):
        # Run Django's password validators (length, common passwords, ...)
        candidate = User(name=attrs.get("name"), email=attrs.get("email"))
        try:
            validate_password(attrs["password"], user=candidate)
        except Exception as exc:  # django ValidationError -> DRF ValidationError
            raise serializers.ValidationError({"password": list(exc.messages)})
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer(TokenObtainPairSerializer):
    """
    Standard SimpleJWT login (email + password -> access & refresh tokens),
    extended to also return the user's details and to put `name` in the token.
    """

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["name"] = user.name   # custom claims inside the JWT payload
        token["email"] = user.email
        return token

    def validate(self, attrs):
        attrs[self.username_field] = attrs.get(self.username_field, "").lower().strip()
        data = super().validate(attrs)  # raises 401 if credentials are wrong
        data["user"] = UserSerializer(self.user).data
        return data
