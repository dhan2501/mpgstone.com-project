from django.contrib import admin
from django import forms
from django.utils.html import format_html
from .models import *
from django.contrib import admin
from django.contrib.admin import AdminSite
from django.utils.safestring import mark_safe
from ckeditor.widgets import CKEditorWidget
from django import forms
from ckeditor_uploader.widgets import CKEditorUploadingWidget


admin.site.site_header = "MPGStone.com"
admin.site.site_title = "MPGStone Admin Portal"
admin.site.index_title = "Welcome to MPGStone Admin"


class CategorySchemaMarkupInline(admin.TabularInline):
    model = CategorySchemaMarkup
    extra = 1  # How many blank schemas to show by default

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('image_tag', 'category_name', 'slug', 'is_active', 'product_count')  # Added product_count
    list_display_links = ('image_tag', 'category_name')  # Make 'image' and 'name' clickable
    inlines = [CategorySchemaMarkupInline]

    def product_count(self, obj):
        return obj.product.count()
    product_count.short_description = 'Product Count'

    def image_tag(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover;" />', obj.image.url)
        return "-"
    image_tag.short_description = 'Image'

    

class ProductSchemaInline(admin.TabularInline):
    model = ProductSchema
    extra = 1  # Show 1 empty schema form by default

class ProductAttributeInline(admin.TabularInline):
    model = ProductAttribute
    extra = 1

class ProductGalleryInline(admin.TabularInline):
    model = ProductGallery
    extra = 1
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductAttributeInline, ProductGalleryInline]
    list_display = ('id', 'image_tag', 'name', 'category', 'short_description')  # 👈 Add image_tag here
    inlines = [ProductSchemaInline]
    list_display_links = ('image_tag', 'name')  # Make 'id' and 'name' clickable
    search_fields = ('name', 'description')
    list_filter = ['category']
    ordering = ('-id',)
    list_per_page = 50

    def image_tag(self, obj):
        if obj.image:  # assuming your model has an ImageField named `image`
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover;" />', obj.image.url)
        return "-"
    image_tag.short_description = 'Image'  # 👈 This will set the column name to 'Image'

    def short_description(self, obj):
        # Assuming 'description' is a field in the model and is a string
        words = obj.description.split()[:20]  # Split the description into words and take the first 20
        return ' '.join(words)  # Join the words back into a string
    short_description.short_description = 'Description'  # Set the column name to 'Description'


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'url', 'parent', 'position','order', 'is_active')
    list_filter = ('parent', 'position', 'is_active')
    ordering = ('order',)


@admin.register(SocialMediaLink)
class SocialMediaLinkAdmin(admin.ModelAdmin):
    list_display = ('platform', 'url', 'is_active')

@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'enquiry_button_text', 'enquiry_button_link', 'image_tag')

    def image_tag(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="100" height="auto" />', obj.image.url)
        return "-"
    image_tag.short_description = 'Image'



# Define a custom form for the Blog model


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)

class BlogAdminForm(forms.ModelForm):
    class Meta:
        model = Blog
        fields = '__all__'  # Include all fields in the form
        widgets = {
            'content': CKEditorWidget(),  # Using CKEditor for the content field
        }

# Register Blog model with a custom admin interface

class BlogSchemaInline(admin.TabularInline):
    model = BlogSchema
    extra = 1  # Show one empty form by default

@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    form = BlogAdminForm  # Use the custom form with CKEditor
    list_display = ('title', 'date_posted', 'updated_at', 'image_tag')  # Customize list display
    inlines = [BlogSchemaInline]
    prepopulated_fields = {'slug': ('title',)}  # Automatically generate slug from title
    list_filter = ('title', 'date_posted', 'updated_at')  # Filter by title and date posted

    # Custom method for displaying image as a thumbnail in the list view
    def image_tag(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="100" height="auto" />', obj.image.url)
        return "-"
    image_tag.short_description = 'Image'  # Customize column name for the image tag

@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'display_rating', 'created_at', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'email', 'comment')

    def display_rating(self, obj):
        return '★' * obj.rating + '☆' * (5 - obj.rating)
    display_rating.short_description = 'Rating'

@admin.register(Subscriber)
class SubscribeAmin(admin.ModelAdmin):
    list_display = ('id','email')


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('name', 'verified', 'rating')
    list_filter = ('verified', 'rating')
    search_fields = ('name', 'testimonial')
    readonly_fields = ('profile_image_preview',)
    fields = ('name', 'verified', 'profile_image', 'profile_image_preview', 'rating', 'testimonial')
    
    def profile_image_preview(self, obj):
        if obj.profile_image:
            return mark_safe(f'<img src="{obj.profile_image.url}" width="100" height="100" style="object-fit:cover; border-radius:8px;" />')
        return "No image"

    profile_image_preview.short_description = 'Image Preview'


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'email', 'phone_number', 'message', 'created_at']
    search_fields = ['name', 'email', 'phone_number', 'message']
    list_filter = ['created_at']
    readonly_fields = ['id', 'created_at']

@admin.register(ContactDetail)
class ContactDetailAdmin(admin.ModelAdmin):
    list_display = ('display_phones', 'display_emails', 'address')
    search_fields = ('phones', 'emails', 'address')

    def display_phones(self, obj):
        return ", ".join(obj.get_phone_list())
    display_phones.short_description = 'Phone Numbers'

    def display_emails(self, obj):
        return ", ".join(obj.get_email_list())
    display_emails.short_description = 'Email Addresses'


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('product_name', 'name', 'email', 'phone_number', 'created_at')
    search_fields = ('product_name', 'name', 'email')

@admin.register(Comment)
class BlogCommentAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'blog', 'created_at', 'is_active')
    list_filter = ('is_active', 'created_at', 'blog')
    search_fields = ('name', 'email', 'comment')
    actions = ['approve_comments']

    def approve_comments(self, request, queryset):
        queryset.update(is_active=True)
    approve_comments.short_description = "Mark selected comments as active"


@admin.register(ProductCatalogue)
class ProductCatalogueAdmin(admin.ModelAdmin):
    list_display = ('name', 'thumbnail_tag', 'pdf_link')
    readonly_fields = ('thumbnail_tag', 'pdf_link')


@admin.register(LegalPage)
class LegalPageAdmin(admin.ModelAdmin):
    list_display = ('page_type',)



class HomePageContentAdminForm(forms.ModelForm):
    content = forms.CharField(widget=CKEditorUploadingWidget())

    class Meta:
        model = HomePageContent
        fields = '__all__'


class SchemaBlockAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name',)


class HomePageContentAdmin(admin.ModelAdmin):
    form = HomePageContentAdminForm
    list_display = ('title', 'updated_at')
    filter_horizontal = ('schemas',)
    readonly_fields = ('updated_at',)


admin.site.register(SchemaBlock, SchemaBlockAdmin)
admin.site.register(HomePageContent, HomePageContentAdmin)


@admin.register(PageMeta)
class PageMetaAdmin(admin.ModelAdmin):
    list_display = ('page', 'meta_title', 'meta_keywords', 'canonical_url', 'robots_tag')
    search_fields = ('page', 'meta_title', 'meta_description', 'meta_keywords')
    list_filter = ('page',)

    fieldsets = (
        ('Page Selection', {
            'fields': ('page',)
        }),
        ('Meta Tags', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords')
        }),
        ('Open Graph (OG)', {
            'fields': ('og_title', 'og_description')
        }),
        ('Twitter Tags', {
            'fields': ('twitter_title', 'twitter_description')
        }),
        ('SEO Settings', {
            'fields': ('canonical_url', 'robots_tag', 'publisher')
        }),
    )


# About Page
class SectionInline(admin.TabularInline):
    model = Section
    extra = 0

@admin.register(AboutPage)
class AboutPageAdmin(admin.ModelAdmin):
    list_display = ['title']
    inlines = [SectionInline]

@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ['section_type', 'title']