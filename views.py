from django.http import JsonResponse
import json
from .models import *
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
# from rest_framework.decorators import api_view
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status, generics
from django.views.decorators.csrf import csrf_exempt
# from .serializers import ProductReviewSerializer
from  core.serializers import ProductSerializer, ProductReviewSerializer

from rest_framework.views import APIView
from .serializers import ReviewSerializer, ContactMessageSerializer, ContactDetailSerializer, LegalPageSerializer, HomePageContentSerializer, PageMetaSerializer, AboutPageSerializer, BlogCategorySerializer
from django.utils.timezone import now

from django.views.decorators.http import require_GET
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from bs4 import BeautifulSoup

from django.utils._os import safe_join
from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from pathlib import Path
import os
import mimetypes
@staff_member_required
def ckeditor_latest_first(request):
    """
    Custom CKEditor browse view that sorts files by last modified (latest first).
    """
    media_root = settings.MEDIA_ROOT
    ck_path = settings.CKEDITOR_UPLOAD_PATH
    full_path = safe_join(media_root, ck_path)

    files = []
    path = Path(full_path)

    for file in path.glob("**/*"):
        if file.is_file():
            mime_type, _ = mimetypes.guess_type(file.name)
            if mime_type and mime_type.startswith("image/"):
                files.append({
                    'url': settings.MEDIA_URL + ck_path + '/' + file.relative_to(full_path).as_posix(),
                    'name': file.name,
                    'mtime': file.stat().st_mtime,
                })

    # Sort by most recent modification time
    files.sort(key=lambda x: x['mtime'], reverse=True)

    # Paginate (16 items per page like CKEditor default)
    paginator = Paginator(files, 16)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    return render(request, 'ckeditor/browse_custom_admin.html', {
        'files': page_obj,
        'page_range': paginator.page_range,
        'page_obj': page_obj,
        'func_num': request.GET.get("CKEditorFuncNum"),
    })






def index(request):
    return render(request, "index.html")

def menu_list(request):
    menuitems = list(MenuItem.objects.values())
    return JsonResponse(menuitems, safe=False)


@require_GET
def product_list_api(request):
    category_name = request.GET.get('category')
    slug = request.GET.get('slug')  # updated to match URL param
    limit = request.GET.get('limit')

    products = Product.objects.all()

    if slug:
        products = products.filter(slug=slug)

    if category_name:
        products = products.filter(category__category_name__iexact=category_name)

    if limit:
        try:
            limit = int(limit)
            products = products[:limit]
        except ValueError:
            pass  # Ignore invalid limit values

    data = []
    for product in products:
        image_url = request.build_absolute_uri(product.image.url) if product.image else None
        attributes = [
            {"title": attr.title, "value": attr.value}
            for attr in product.attributes.all()
        ]
        gallery = [
            {
                "image": request.build_absolute_uri(img.image.url),
                "alt_text": img.alt_text
            }
            for img in product.gallery_images.all()
        ]
        data.append({
            "id": product.id,
            "name": product.name,
            "slug": product.slug,
            "image": image_url,
            "alt_text" : product.alt_text,
            "category": product.category.category_name,
            "descriptions": product.description,
            "meta_title": product.meta_title,
            "meta_description": product.meta_description,
            "meta_image": request.build_absolute_uri(product.meta_image.url) if product.meta_image else None,  # ✅ added
            "og_title": product.og_title,
            "og_decriptions": product.og_description,
            "twitter_title": product.og_title,
            "twitter_decriptions": product.og_description,
            "meta_keywords": product.meta_keywords,
            "canonical_url": product.canonical_url,
            "robots_tag": product.robots_tag,
            "publisher" : product.publisher,
            # ✅ Updated to handle multiple schema markups
            "schema_markup": [
                {"name": schema.name, "markup": schema.schema_markup}
                for schema in product.schemas.all()
            ],
            "attributes": attributes,
            "gallery_images": gallery,
            "date_posted": product.date_posted.strftime("%Y-%m-%d %H:%M:%S") if product.date_posted else None,
            "updated_at": product.updated_at.strftime("%Y-%m-%d %H:%M:%S") if product.updated_at else None,  # ✅ Add this line
        })

    return JsonResponse(data, safe=False)


def category_list(request):
    categories = Category.objects.filter(is_active=True)
    data = []

    for category in categories:
        data.append({
            "id": category.id,
            "category_name": category.category_name,
            "slug": category.slug,
            "alt_text" : category.alt_text,
            "meta_title": category.meta_title,
            "meta_description": category.meta_description,
            "meta_image": request.build_absolute_uri(category.meta_image.url) if category.meta_image else None,  # ✅ added
            "og_title": category.og_title,
            "og_decriptions": category.og_description,
            "twitter_title": category.og_title,
            "twitter_decriptions": category.og_description,
            "meta_keywords": category.meta_keywords,
            "canonical_url": category.canonical_url,
            "robots_tag": category.robots_tag,
            "publisher" : category.publisher,
            # Multiple schema markup support
            "schemas": [
                {
                    "id": schema.id,
                    "name": schema.name,
                    "schema_json": schema.schema_json
                } for schema in category.schemas.all()
            ],
            "image": request.build_absolute_uri(category.image.url) if category.image else None,
            "list_page_image": request.build_absolute_uri(category.list_page_image.url) if category.list_page_image else None,
            "list_page_image_alt_text": category.list_page_image_alt_text,
            "short_description" : category.short_description,
            "descriptions" : category.description,
            "is_active": category.is_active,
            "date_posted": category.date_posted.strftime("%Y-%m-%d %H:%M:%S") if category.date_posted else None,
            "updated_at": category.updated_at.strftime("%Y-%m-%d %H:%M:%S") if category.updated_at else None,  # ✅ Add this line
        })

    return JsonResponse(data, safe=False)


def banner_api(request):
    banners = Banner.objects.all()
    data = []

    for banner in banners:
        image_url = request.build_absolute_uri(banner.image.url) if banner.image else None

        data.append({
            "id": banner.id,
            "title": banner.title,
            "subtitle": banner.subtitle,
            "image": image_url,
            "alt_text" : banner.alt_text,
            "enquiry_button_text": banner.enquiry_button_text,
            "enquiry_button_link": banner.enquiry_button_link,
        })

    return JsonResponse(data, safe=False)


def blog_list(request):
    blogs = Blog.objects.all()
    blog_data = []

    for blog in blogs:
        image_url = request.build_absolute_uri(blog.image.url) if blog.image else None

         # Process content to convert <img src="/media/..."> to full URLs
        soup = BeautifulSoup(blog.content, 'html.parser')
        for img in soup.find_all('img'):
            src = img.get('src')
            if src and src.startswith('/'):
                img['src'] = request.build_absolute_uri(src)

        blog_data.append({
            "id": blog.id,
            "title": blog.title,
            "slug": blog.slug,
            "breadcrumb": blog.breadcrumb,
            "description": blog.description,
            "image": image_url,
            "alt_text" : blog.alt_text,
            "meta_title": blog.meta_title,
            "meta_description": blog.meta_description,
            "meta_image": request.build_absolute_uri(blog.meta_image.url) if blog.meta_image else None,  # ✅ added
            "og_title": blog.og_title,
            "og_decriptions": blog.og_description,
            "twitter_title": blog.og_title,
            "twitter_decriptions": blog.og_description,
            "meta_keywords": blog.meta_keywords,
            "canonical_url": blog.canonical_url,
            "robots_tag": blog.robots_tag,
            "publisher" : blog.publisher,
            "schema_markup": [
                {"name": schema.name, "markup": schema.schema_markup}
                for schema in blog.schemas.all()
            ],
            # "content": blog.content,
            "content": str(soup),
            "category": {
                "id": blog.category.id,
                "name": blog.category.name,
                "slug": blog.category.slug,
                "blog_count": blog.category.blogs.count()  # ✅ Added
            } if blog.category else None,
            "date_posted": blog.date_posted.strftime("%Y-%m-%d %H:%M:%S") if blog.date_posted else None,
            "updated_at": blog.updated_at.strftime("%Y-%m-%d %H:%M:%S") if blog.updated_at else None,  # ✅ Add this line
        })

    response = {
        "current_time": now().strftime("%Y-%m-%d %H:%M:%S"),
        "blogs": blog_data
    }

    return JsonResponse(response)

def product_api(request, pk):
    product = get_object_or_404(Product, id=pk)
    image_url = request.build_absolute_uri(product.image.url) if product.image else None

    # Fetch all attributes related to the product
    attributes = product.attributes.all().values('title', 'value')

    data = {
        "id": product.id,
        "name": product.name,
        "description": product.description,
        "image": image_url,
        "attributes": list(attributes),  # Convert queryset to list of dicts
    }

    return JsonResponse(data)

    
@api_view(['GET', 'POST'])
@csrf_exempt
def reviews_list(request):
    """
    GET /api/reviews/?product_id=3
    - Returns a list of reviews.
    - If product_id is provided, filters reviews by product.

    POST /api/reviews/
    - Creates a new review.
    - Required fields: product_id, user_name, email, rating, comment
    """
    if request.method == 'GET':
        product_id = request.GET.get('product_id')

        if product_id:
            try:
                product_id = int(product_id)
                reviews = ProductReview.objects.filter(product_id=product_id).values()
            except ValueError:
                return JsonResponse({"error": "Invalid product_id"}, status=400)
        else:
            reviews = ProductReview.objects.all().values()

        return JsonResponse(list(reviews), safe=False)

    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            product_id = data.get('product_id')
            name = data.get('name')
            email = data.get('email')
            rating = data.get('rating')
            comment = data.get('comment')

            # Basic validation
            if not all([product_id, name, email, rating, comment]):
                return JsonResponse({"error": "Missing required fields"}, status=400)

            review = ProductReview.objects.create(
                product_id=product_id,
                name=name,
                email = email,
                rating=rating,
                comment=comment,
                created_at=timezone.now()
            )

            return JsonResponse({"success": True, "review_id": review.id}, status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


@api_view(['GET'])
def product_detail(request, pk):
    try:
        product = Product.objects.get(pk=pk)
        serializer = ProductSerializer(product)
        return Response(serializer.data)
    except Product.DoesNotExist:
        return Response({'error': 'Product not found'}, status=404)


# without popup thankyou page
def submit_review(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        comment = request.POST.get('comment')

        ProductReview.objects.create(
            name=name,
            email=email,
            comment=comment,
            is_active=False  # Default; can be omitted
        )
        return redirect('thank_you')  # Redirect after submission

    return render(request, 'reviews/review_form.html')

# With popup
def submit_review(request):
    success = False

    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        comment = request.POST.get('comment')

        ProductReview.objects.create(
            name=name,
            email=email,
            comment=comment,
            is_active=False
        ) 
        success = True  # trigger popup

    return render(request, 'reviews/review_form.html', {'success': success})

def thank_you(request):
    return render(request, 'thank_you.html')


def create_blog(request):
    success = False

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        image = request.FILES.get('image')
        meta_title = request.POST.get('meta_title')
        meta_description = request.POST.get('meta_description')
        content = request.POST.get('content')

        Blog.objects.create(
            title=title,
            description=description,
            image=image,
            meta_title=meta_title,
            meta_description=meta_description,
            content=content
        )

        success = True

    return render(request, 'blog/blog_form.html', {'success': success})


def products_list(request):
    products = Product.objects.all()  # Fetch all products
    return render(request, 'product.html', {'products': products})

def products_detail(request, pk):
    product = get_object_or_404(Product, id=pk)
    return render(request, 'product_detail.html', {'product': product})


@csrf_exempt  # For simplicity, exempt CSRF (better to use csrf token in production)
def subscribe_api(request):
    # if request.method == "GET":
    #     return JsonResponse({"message": "API is working, send POST to subscribe"})
    if request.method == "GET":
        subscribers = Subscriber.objects.all().values('id', 'email')
        return JsonResponse({"subscribers": list(subscribers)}, safe=False)
    
    elif request.method == "POST":
        try:
            data = json.loads(request.body)
            email = data.get('email')
            if not email:
                return JsonResponse({"error": "Email is required"}, status=400)
            
            subscriber, created = Subscriber.objects.get_or_create(email=email)
            if created:
                return JsonResponse({"message": "Successfully subscribed"}, status=201)
            else:
                return JsonResponse({"message": "Email already subscribed"}, status=200)
        
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    else:
        return JsonResponse({"error": "Invalid request method"}, status=405)
    

def subscribe_page(request):
    return render(request, 'subscribe.html')


def testimonial_list(request):
    testimonials = Testimonial.objects.all()
    testimonial_data = []

    for t in testimonials:
        image_url = request.build_absolute_uri(t.profile_image.url) if t.profile_image else None
        testimonial_data.append({
            "id": t.id,
            "name": t.name,
            "verified": t.verified,
            "profile_image": image_url,
            "rating": t.rating,
            "testimonial": t.testimonial
        })

    response = {
        "current_time": now().strftime("%Y-%m-%d %H:%M:%S"),
        "testimonials": testimonial_data
    }

    return JsonResponse(response)



class CreateReviewAPIView(APIView):
    def get(self, request, product_id):
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response({"error": "Product not found."}, status=status.HTTP_404_NOT_FOUND)

        reviews = ProductReview.objects.filter(product=product, is_active=True).order_by('-created_at')
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, product_id):
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response({"error": "Product not found."}, status=status.HTTP_404_NOT_FOUND)

        data = request.data.copy()
        data['product'] = product.id

        serializer = ReviewSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    


class ContactMessageView(APIView):
    def post(self, request):
        serializer = ContactMessageSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Message received successfully.'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    



def social_media_links(request):
    links = SocialMediaLink.objects.all()
    link_data = []

    for link in links:
        link_data.append({
            "id": link.id,
            "platform": link.platform,
            "iconclass" : link.icon_class,
            "url": link.url if hasattr(link, 'url') else None  # Add this field in your model if needed
            
        })

    response = {
        "current_time": now().strftime("%Y-%m-%d %H:%M:%S"),
        "social_media_links": link_data
    }

    return JsonResponse(response)


class ContactDetailView(generics.RetrieveAPIView):
    
    serializer_class = ContactDetailSerializer

    def get_object(self):
        # Return the first ContactDetail entry
        return ContactDetail.objects.first()
    

@csrf_exempt
@require_http_methods(["GET", "POST"])
def post_enquiry_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)

            product_name = data.get('product_name')
            name = data.get('name')
            email = data.get('email')
            phone_number = data.get('phone_number')
            message = data.get('message')

            # Basic validation
            if not all([product_name, name, email, phone_number, message]):
                return JsonResponse({'error': 'All fields are required.'}, status=400)

            # Save enquiry
            Enquiry.objects.create(
                product_name=product_name,
                name=name,
                email=email,
                phone_number=phone_number,
                message=message
            )

            return JsonResponse({'message': 'Enquiry submitted successfully.'}, status=201)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON.'}, status=400)

    elif request.method == 'GET':
        enquiries = Enquiry.objects.all().order_by('-created_at')
        data = []
        for enquiry in enquiries:
            data.append({
                'id': enquiry.id,
                'product_name': enquiry.product_name,
                'name': enquiry.name,
                'email': enquiry.email,
                'phone_number': enquiry.phone_number,
                'message': enquiry.message,
                'created_at': enquiry.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            })
        return JsonResponse(data, safe=False)
    


@api_view(['GET', 'POST'])
@csrf_exempt
def blog_comments(request):
    if request.method == 'GET':
        blog_id = request.GET.get('blog_id')
        if blog_id:
            try:
                blog_id = int(blog_id)
                comments = Comment.objects.filter(blog_id=blog_id, is_active=True).values()
            except ValueError:
                return JsonResponse({"error": "Invalid blog_id"}, status=400)
        else:
            comments = Comment.objects.filter(is_active=True).values()
        return JsonResponse(list(comments), safe=False)

    elif request.method == 'POST':
        try:
            # For application/json
            if request.content_type == "application/json":
                data = json.loads(request.body)
                blog_id = data.get('blog_id')
                name = data.get('name')
                email = data.get('email')
                comment_text = data.get('comment')

            # For form-data or x-www-form-urlencoded
            else:
                blog_id = request.POST.get('blog_id')
                name = request.POST.get('name')
                email = request.POST.get('email')
                comment_text = request.POST.get('comment')

            if not all([blog_id, name, email, comment_text]):
                return JsonResponse({"error": "Missing required fields"}, status=400)

            comment = Comment.objects.create(
                blog_id=blog_id,
                name=name,
                email=email,
                comment=comment_text,
                created_at=timezone.now()
            )

            return JsonResponse({"success": True, "comment_id": comment.id}, status=201)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
        

def product_catalogue_api(request):
    catalogues = ProductCatalogue.objects.all()
    data = []

    for catalogue in catalogues:
        thumbnail_url = request.build_absolute_uri(catalogue.thumbnail.url) if catalogue.thumbnail else None
        pdf_url = request.build_absolute_uri(catalogue.pdf_file.url) if catalogue.pdf_file else None

        data.append({
            "id": catalogue.id,
            "name": catalogue.name,
            "thumbnail": thumbnail_url,
            "pdf_file": pdf_url,
        })

    return JsonResponse(data, safe=False)



class LegalPageDetailView(APIView):
    def get(self, request, page_type):
        try:
            page = LegalPage.objects.get(page_type=page_type)
            serializer = LegalPageSerializer(page)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except LegalPage.DoesNotExist:
            return Response({"error": "Page not found."}, status=status.HTTP_404_NOT_FOUND)
        

class HomePageContentView(APIView):
    def get(self, request):
        try:
            homepage = HomePageContent.objects.prefetch_related('schemas').latest('updated_at')
            serializer = HomePageContentSerializer(homepage, context={'request': request})  # ✅ added context
            return Response(serializer.data)
        except HomePageContent.DoesNotExist:
            return Response({"error": "Homepage content not found."}, status=404)

class PageMetaAPIView(APIView):
    def get(self, request):
        page = request.GET.get('page')
        if page:
            try:
                meta = PageMeta.objects.get(page=page)
                serializer = PageMetaSerializer(meta)
                return Response(serializer.data)
            except PageMeta.DoesNotExist:
                return Response({'error': 'Page meta not found.'}, status=status.HTTP_404_NOT_FOUND)
        else:
            # Return list of available pages for dropdown
            return Response({
                'available_pages': dict(PageMeta.PAGE_CHOICES)
            })


# About Page
class AboutPageAPIView(APIView):
    def get(self, request):
        about = AboutPage.objects.first()
        if about:
            serializer = AboutPageSerializer(about, context={'request': request})
            return Response(serializer.data)
        return Response({"detail": "About page not found."}, status=404)



# blog count show
class BlogCategoryList(APIView):
    def get(self, request):
        categories = BlogCategory.objects.all()
        serializer = BlogCategorySerializer(categories, many=True)
        return Response(serializer.data)