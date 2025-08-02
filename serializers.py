from rest_framework import serializers
# from .models import ProductReview, Product, Testimonial, ContactMessage, ContactDetail, LegalPage, SchemaBlock, HomePageContent
from .models import *
from phonenumber_field.serializerfields import PhoneNumberField as PhoneNumberSerializerField
class ProductReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductReview
        fields = '__all__'

        
class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'


class TestimonialSerializer(serializers.ModelSerializer):
    profile_image = serializers.SerializerMethodField()

    class Meta:
        model = Testimonial
        fields = ['id', 'name', 'verified', 'profile_image', 'rating', 'title', 'testimonial']

    def get_profile_image(self, obj):
        request = self.context.get('request')
        if obj.profile_image and request:
            return request.build_absolute_uri(obj.profile_image.url)
        return None
    
class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductReview
        fields = ['id', 'product', 'name', 'email', 'rating', 'comment', 'created_at']


class ContactMessageSerializer(serializers.ModelSerializer):
    phone_number = serializers.CharField()
    class Meta:
        model = ContactMessage
        fields = ['id', 'name', 'email', 'phone_number', 'message']


class ContactDetailSerializer(serializers.ModelSerializer):
    phones = serializers.SerializerMethodField()
    emails = serializers.SerializerMethodField()

    class Meta:
        model = ContactDetail
        fields = ['phones', 'emails', 'address']

    def get_phones(self, obj):
        return obj.get_phone_list()

    def get_emails(self, obj):
        return obj.get_email_list()
    

class LegalPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = LegalPage
        fields = ['page_type', 'content']



class SchemaBlockSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchemaBlock
        fields = ['id', 'name', 'schema_json']


class HomePageContentSerializer(serializers.ModelSerializer):
    schemas = SchemaBlockSerializer(many=True)
    meta_image = serializers.SerializerMethodField()

    class Meta:
        model = HomePageContent
        fields = [
            'id',
            'title',
            'content',
            'meta_title',
            'meta_description',
            'meta_image',
            'og_title',
            'og_description',
            'twitter_title',
            'twitter_description',
            'meta_keywords',
            'canonical_url',
            'robots_tag',
            'publisher',
            'schemas',
            'updated_at'
        ]

    def get_meta_image(self, obj):
        request = self.context.get('request')
        if obj.meta_image and request:
            return request.build_absolute_uri(obj.meta_image.url)
        elif obj.meta_image:
            return obj.meta_image.url
        return None


class PageMetaSerializer(serializers.ModelSerializer):
    class Meta:
        model = PageMeta
        fields = [
            'page',
            'meta_title',
            'meta_description',
            'meta_image',
            'meta_keywords', 
            'og_title',
            'og_description',
            'twitter_title',
            'twitter_description',
            'canonical_url',
            'robots_tag',
            'publisher',
        ]


# About Page 

class SectionSerializer(serializers.ModelSerializer):
    icon_url = serializers.SerializerMethodField()

    class Meta:
        model = Section
        fields = ['section_type', 'title', 'description', 'icon_url', 'icon_alt']

    def get_icon_url(self, obj):
        request = self.context.get('request')
        if obj.icon and request:
            return request.build_absolute_uri(obj.icon.url)
        return None

class AboutPageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    sections = SectionSerializer(many=True, read_only=True)

    class Meta:
        model = AboutPage
        fields = ['title', 'image_url', 'image_alt', 'description1', 'description2', 'sections']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None



class BlogCategorySerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='name')
    category_slug = serializers.CharField(source='slug')
    blog_count = serializers.SerializerMethodField()

    class Meta:
        model = BlogCategory
        fields = ['category_name', 'category_slug', 'blog_count']

    def get_blog_count(self, obj):
        return obj.blogs.count()