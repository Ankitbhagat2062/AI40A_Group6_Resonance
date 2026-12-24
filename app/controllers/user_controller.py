import json
import os
import re
from werkzeug.utils import secure_filename
from flask import g,  current_app, flash, redirect, request, url_for ,abort
from app.controllers.base_controller import BaseController
from app.models.blog_article import BlogArticleModel
from app.models.user import UserModel
from app.models.activity import ActivityModel
from app.models.user_record import DogRecordModel
from app.models.quiz_result import QuizResultModel, ContactMessageModel
from app.services.calculators import CALCULATOR_CATALOG ,CALCULATOR_CATEGORIES
from app.services.blog_data import get_blog_map
import cloudinary
import cloudinary.uploader

ALLOWED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}

def _configure_cloudinary() -> None:
    cloudinary.config(
        cloud_name=current_app.config.get("CLOUDINARY_CLOUD_NAME", ""),
        api_key=current_app.config.get("CLOUDINARY_API_KEY", ""),
        api_secret=current_app.config.get("CLOUDINARY_API_SECRET", ""),
        secure=True,
    )

def _upload_blog_image_to_cloudinary(file_storage, folder: str = "resonance/blog") -> str | None:
    if not file_storage or not file_storage.filename:
        return None

    safe_name = secure_filename(file_storage.filename)
    _, ext = os.path.splitext(safe_name.lower())
    if ext not in ALLOWED_IMAGE_EXTS:
        return None

    stem = re.sub(r"[^a-z0-9-]+", "-", os.path.splitext(safe_name)[0].lower()).strip("-") or "blog-cover"
    temp_dir = os.path.join(current_app.static_folder, "images", "blog")
    os.makedirs(temp_dir, exist_ok=True)
    temp_path = os.path.join(temp_dir, f"tmp_{stem}{ext}")

    file_storage.save(temp_path)
    try:
        _configure_cloudinary()
        result = cloudinary.uploader.upload(
            temp_path,
            folder=folder,
            public_id=stem,
            overwrite=True,
            resource_type="image",
        )
        return result.get("secure_url")
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
            
class UserController(BaseController):
    """Admin overview, analytics, and user account management."""

    @classmethod
    def _summary_counts(cls):
        return {
            "total_users": UserModel.count_all(),
            "total_activities": ActivityModel.count_all(),
            "total_dogs": DogRecordModel.count_all(),
            "total_quizzes": QuizResultModel.count_all(),
            "total_messages": ContactMessageModel.count_all(),
        }

    @classmethod
    def admin_home(cls):
        counts = cls._summary_counts()
        recent_logs = ActivityModel.recent_with_users(limit=8)
        return cls.render(
            "admin/admin_home.html",
            counts=counts,
            recent_logs=recent_logs,
            active_nav="profile",
        )

    @classmethod
    def analytics(cls):
        counts = cls._summary_counts()
        logs = ActivityModel.all_for_analytics()

        # 1. Calculator / Tool analytics (all 6 catalog tools)
        calc_runs = {}
        calc_users = {}
        for row in logs:
            if row.get("activity_type") == "calculator":
                slug = (row.get("item_key") or "").strip()
                calc_runs[slug] = calc_runs.get(slug, 0) + 1
                if row.get("user_id") is not None:
                    calc_users.setdefault(slug, set()).add(row["user_id"])

        total_calc_runs = sum(calc_runs.values())
        calc_analytics = []
        for calc in CALCULATOR_CATALOG:
            slug = calc["slug"]
            runs = calc_runs.get(slug, 0)
            u_count = len(calc_users.get(slug, set()))
            pct = round((runs / total_calc_runs) * 100, 1) if total_calc_runs else 0.0
            calc_analytics.append({
                "slug": slug,
                "name": calc.get("short_name") or calc["name"],
                "runs": runs,
                "unique_users": u_count,
                "pct": pct,
            })

        # 2. Blog / Article reads & category breakdown
        blog_map = get_blog_map()
        cat_reads = {}
        cat_users = {}
        article_reads = {}
        for row in logs:
            if row.get("activity_type") == "blog":
                art_id = (row.get("item_key") or "").strip()
                art = blog_map.get(art_id)
                category = (art.get("category") if art else None) or "General"
                title = (art.get("title") if art else None) or row.get("item_label") or art_id
                cat_reads[category] = cat_reads.get(category, 0) + 1
                if row.get("user_id") is not None:
                    cat_users.setdefault(category, set()).add(row["user_id"])
                article_reads[title] = article_reads.get(title, 0) + 1

        total_blog_reads = sum(cat_reads.values())
        blog_category_stats = [
            {
                "category": cat,
                "reads": cnt,
                "unique_users": len(cat_users.get(cat, set())),
                "pct": round((cnt / total_blog_reads) * 100, 1) if total_blog_reads else 0.0,
            }
            for cat, cnt in sorted(cat_reads.items(), key=lambda x: -x[1])
        ]
        top_articles = [
            {"title": k, "reads": v}
            for k, v in sorted(article_reads.items(), key=lambda x: -x[1])[:8]
        ]

        # 3. Quiz analytics (participants & top breed match scores)
        quiz_rows = QuizResultModel.all_with_users()
        quiz_unique_users = {q["user_id"] for q in quiz_rows if q.get("user_id") is not None}
        breed_scores = {}
        quiz_history = []
        for q in quiz_rows:
            top_name = "—"
            top_score = 0
            try:
                breeds = json.loads(q.get("top_breeds_json") or "[]")
                if isinstance(breeds, list) and breeds:
                    first = breeds[0]
                    top_name = first.get("name", "Match")
                    top_score = int(first.get("score") or 0)
                    breed_scores.setdefault(top_name, []).append(top_score)
            except (TypeError, ValueError):
                pass
            quiz_history.append({
                "user_name": q["user_name"],
                "top_breed": top_name,
                "score": top_score,
                "created_at": q["created_at"],
            })

        breed_avg_stats = [
            {
                "breed": b,
                "attempts": len(scores),
                "avg_score": round(sum(scores) / len(scores), 1) if scores else 0.0,
            }
            for b, scores in sorted(breed_scores.items(), key=lambda x: -len(x[1]))
        ]

        # 4. Contact messages
        contact_messages = ContactMessageModel.list_all()
        unique_senders = {(m.get("email") or "").strip().lower() for m in contact_messages if m.get("email")}

        return cls.render(
            "admin/admin_analytics.html",
            counts=counts,
            calc_analytics=calc_analytics,
            total_calc_runs=total_calc_runs,
            blog_category_stats=blog_category_stats,
            top_articles=top_articles,
            total_blog_reads=total_blog_reads,
            quiz_unique_users_count=len(quiz_unique_users),
            breed_avg_stats=breed_avg_stats,
            quiz_history=quiz_history,
            contact_messages=contact_messages,
            unique_emailers_count=len(unique_senders),
            active_nav="profile",
        )

    @classmethod
    def list_users(cls):
        users = UserModel.list_all()
        return cls.render("admin/admin_users.html", users=users, active_nav="profile")

    @classmethod
    def toggle_role(cls, user_id: int):
        if user_id == g.current_user["id"]:
            flash("You cannot change your own active admin role.", "error")
            return redirect(url_for("users.list_users"))
        target = UserModel.find_by_id(user_id)
        if not target:
            flash("User account not found.", "error")
            return redirect(url_for("users.list_users"))
        new_role = "user" if target["role"] == "admin" else "admin"
        UserModel.update_role(user_id, new_role)
        flash(f"Updated {target['name']} role to {new_role}.", "success")
        return redirect(url_for("users.list_users"))

    @classmethod
    def delete_user(cls, user_id: int):
        if user_id == g.current_user["id"]:
            flash("Use Profile Settings to delete your own account.", "error")
            return redirect(url_for("users.list_users"))
        UserModel.delete_by_id(user_id)
        flash("User account deleted.", "info")
        return redirect(url_for("users.list_users"))

    @classmethod
    def create_page(cls):
        return cls.render(
            "admin/admin_create_blog.html",
            calculator_categories=CALCULATOR_CATEGORIES,
            active_nav="profile",
        )
   
    @classmethod
    def create_submit(cls):
        title = request.form.get("title", "").strip()
        if not title:
            flash("Title is required.", "error")
            return redirect(url_for("users.create_page"))

        image_file = request.files.get("image_file")
        uploaded_url = None
        if image_file and image_file.filename:
            try:
                uploaded_url = _upload_blog_image_to_cloudinary(image_file)
            except Exception as exc:
                flash(f"Cloudinary upload failed: {exc}", "error")
                return redirect(url_for("users.create_page"))

            if not uploaded_url:
                flash("Unsupported image format. Use PNG, JPG, JPEG, WEBP, or GIF.", "error")
                return redirect(url_for("users.create_page"))

        image_path = uploaded_url or request.form.get("image", "").strip() or "/static/images/blog_senior.jpg"

        headings = request.form.getlist("section_heading[]")
        bodies = request.form.getlist("section_body[]")
        sections = [
            {"heading": h.strip(), "body": b.strip()}
            for h, b in zip(headings, bodies)
            if h.strip() and b.strip()
        ]

        questions = request.form.getlist("faq_q[]")
        answers = request.form.getlist("faq_a[]")
        faqs = [
            {"q": q.strip(), "a": a.strip()}
            for q, a in zip(questions, answers)
            if q.strip() and a.strip()
        ]

        article_id = BlogArticleModel.create_article(
            {
                "id": request.form.get("id", ""),
                "title": title,
                "subtitle": request.form.get("subtitle", ""),
                "category": request.form.get("category", "Longevity Science"),
                "author": request.form.get("author", ""),
                "published": request.form.get("published", ""),
                "read_time": request.form.get("read_time", "5 min read"),
                "image": image_path,
                "image_alt": request.form.get("image_alt", ""),
                "excerpt": request.form.get("excerpt", ""),
                "pull_quote": request.form.get("pull_quote", ""),
                "sections": sections,
                "faqs": faqs,
            }
        )
        flash(f"Blog '{title}' created ({article_id}).", "success")
        return redirect(url_for("blog.article", article_id=article_id))                            

    #
    @classmethod
    def blog_list(cls):
        blogs = BlogArticleModel.list_all_dicts()
        return cls.render(
            "admin/admin_blog_list.html",
            blogs=blogs,
            active_nav="profile",
        )

    @classmethod
    def edit_page(cls, blog_id: str):
        article = BlogArticleModel.get_by_id(blog_id)
        if not article:
            abort(404)
        return cls.render(
            "admin/admin_edit_blog.html",
            article=article,
            calculator_categories=CALCULATOR_CATEGORIES,
            active_nav="profile",
        )

    @classmethod
    def edit_submit(cls, blog_id: str):
        article = BlogArticleModel.get_by_id(blog_id)
        if not article:
            abort(404)

        title = request.form.get("title", "").strip()
        if not title:
            flash("Title is required.", "error")
            return redirect(url_for("users.edit_page", blog_id=blog_id))

        image_file = request.files.get("image_file")
        uploaded_url = None
        if image_file and image_file.filename:
            try:
                uploaded_url = _upload_blog_image_to_cloudinary(image_file)
            except Exception as exc:
                flash(f"Cloudinary upload failed: {exc}", "error")
                return redirect(url_for("users.edit_page", blog_id=blog_id))

            if not uploaded_url:
                flash("Unsupported image format. Use PNG, JPG, JPEG, WEBP, or GIF.", "error")
                return redirect(url_for("users.edit_page", blog_id=blog_id))

        image_path = uploaded_url or request.form.get("image", "").strip() or article["image"]

        headings = request.form.getlist("section_heading[]")
        bodies = request.form.getlist("section_body[]")
        sections = [
            {"heading": h.strip(), "body": b.strip()}
            for h, b in zip(headings, bodies)
            if h.strip() and b.strip()
        ]

        questions = request.form.getlist("faq_q[]")
        answers = request.form.getlist("faq_a[]")
        faqs = [
            {"q": q.strip(), "a": a.strip()}
            for q, a in zip(questions, answers)
            if q.strip() and a.strip()
        ]

        BlogArticleModel.update_article(
            blog_id,
            {
                "title": title,
                "subtitle": request.form.get("subtitle", ""),
                "category": request.form.get("category", article["category"]),
                "author": request.form.get("author", ""),
                "published": request.form.get("published", ""),
                "read_time": request.form.get("read_time", "6 min read"),
                "image": image_path,
                "image_alt": request.form.get("image_alt", ""),
                "excerpt": request.form.get("excerpt", ""),
                "pull_quote": request.form.get("pull_quote", ""),
                "sections": sections,
                "faqs": faqs,
            },
        )
        flash(f"Blog '{title}' updated.", "success")
        return redirect(url_for("users.blog_list"))

    @classmethod
    def delete_blog(cls, blog_id: str):
        article = BlogArticleModel.get_by_id(blog_id)
        if not article:
            abort(404)
        BlogArticleModel.delete_article(blog_id)
        flash(f"Blog '{article['title']}' deleted.", "info")
        return redirect(url_for("users.blog_list"))

    @classmethod
    def bulk_delete_blogs(cls):
        selected_ids = request.form.getlist("blog_ids")
        if not selected_ids:
            flash("Please select at least one blog to delete.", "error")
            return redirect(url_for("users.blog_list"))
        deleted_count = BlogArticleModel.delete_articles(selected_ids)
        flash(f"Deleted {deleted_count} selected blog(s).", "info")
        return redirect(url_for("users.blog_list"))



