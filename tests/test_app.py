import unittest
from unittest.mock import patch

from app import create_app


class LandingPageTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(
            {
                "TESTING": True,
                "STREAMLIT_APP_URL": "https://classroom.example.test",
            }
        )
        self.client = self.app.test_client()

    def test_all_landing_routes_render(self):
        for route in ("/", "/features", "/workflow", "/about", "/contact"):
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)
                self.assertIn(b"SnapClass", response.data)

    def test_workflow_contains_all_teacher_and_student_steps(self):
        response = self.client.get("/workflow")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Teacher registration", response.data)
        self.assertIn(b"Teacher login", response.data)
        self.assertIn(b"Confirm and save", response.data)
        self.assertIn(b"Optional voice enrollment", response.data)
        self.assertIn(b"Review attendance totals", response.data)

    def test_launch_route_redirects_to_configured_streamlit_url(self):
        response = self.client.get("/launch-app")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "https://classroom.example.test")

    def test_launch_route_defaults_to_deployed_streamlit_app(self):
        with patch.dict("os.environ", {}, clear=True):
            app = create_app({"TESTING": True})
        response = app.test_client().get("/launch-app")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.headers["Location"],
            "https://snapclass-as-app.streamlit.app/",
        )

    def test_launch_route_uses_streamlit_url_from_environment(self):
        with patch.dict(
            "os.environ",
            {"STREAMLIT_APP_URL": "https://classroom.example.test"},
            clear=True,
        ):
            app = create_app({"TESTING": True})
        response = app.test_client().get("/launch-app")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.headers["Location"],
            "https://classroom.example.test",
        )

    def test_invalid_streamlit_url_returns_configuration_error(self):
        for invalid_url in ("not-a-url", "ftp://example.test", "http://["):
            with self.subTest(invalid_url=invalid_url):
                self.app.config["STREAMLIT_APP_URL"] = invalid_url
                response = self.client.get("/launch-app")
                self.assertEqual(response.status_code, 503)
                self.assertIn(b"STREAMLIT_APP_URL", response.data)

    def test_static_logo_is_available(self):
        response = self.client.get("/static/images/Snap_Class.png")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.mimetype.startswith("image/"))
        response.close()

    def test_static_stylesheet_and_script_are_available(self):
        for path, mimetypes in (
            ("/static/css/style.css", ("text/css",)),
            (
                "/static/js/script.js",
                ("text/javascript", "application/javascript"),
            ),
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                status_code = response.status_code
                mimetype = response.mimetype
                response.close()
                self.assertEqual(status_code, 200)
                self.assertTrue(mimetype.startswith(mimetypes))

    def test_classroom_detection_preview_is_available(self):
        response = self.client.get("/static/images/classroom-demo.svg")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "image/svg+xml")
        self.assertIn(b"Four students", response.data)
        response.close()

    def test_role_illustrations_are_available(self):
        for image_name in ("Student.png", "Teacher.png"):
            with self.subTest(image_name=image_name):
                response = self.client.get(f"/static/images/{image_name}")
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.mimetype.startswith("image/"))
                response.close()

    def test_homepage_uses_supplied_screenshots_and_interactive_demos(self):
        response = self.client.get("/")
        self.assertIn(b"images/classroom-demo.svg", response.data)
        self.assertIn(b"images/screens/teacher-records.png", response.data)
        self.assertNotIn(b"Good morning, Aakash", response.data)
        self.assertIn(b"images/screens/photo-capture.png", response.data)
        self.assertIn(b"images/screens/teacher-subjects.png", response.data)
        self.assertIn(b"data-workflow-tab=", response.data)
        self.assertIn(b"data-wave-toggle", response.data)
        self.assertEqual(response.data.count(b'data-count="'), 3)
        self.assertEqual(response.data.count(b'class="face-detection '), 4)
        self.assertEqual(response.data.count(b"<details class=\"faq-item\""), 4)

        screenshot_names = (
            "photo-capture.png",
            "teacher-subjects.png",
            "teacher-records.png",
            "student-dashboard.png",
        )
        for image_name in screenshot_names:
            with self.subTest(image_name=image_name):
                image_response = self.client.get(
                    f"/static/images/screens/{image_name}"
                )
                self.assertEqual(image_response.status_code, 200)
                self.assertEqual(image_response.mimetype, "image/png")
                image_response.close()

    def test_homepage_includes_workflow_about_and_contact_without_extra_nav_tabs(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'id="workflow"', response.data)
        self.assertIn(b"Teacher", response.data)
        self.assertIn(b"Student", response.data)
        self.assertIn(b'id="about"', response.data)
        self.assertIn(b'id="contact"', response.data)
        self.assertIn(b"mailto:aakashsthakare891@gmail.com", response.data)

        navigation = response.data.split(b"</nav>", 1)[0]
        self.assertNotIn(b"How it works", navigation)
        self.assertNotIn(b">About</a>", navigation)
        self.assertNotIn(b">Contact</a>", navigation)

    def test_contact_page_has_email_without_a_submission_form(self):
        response = self.client.get("/contact")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"aakashsthakare891@gmail.com", response.data)
        self.assertIn(b"mailto:aakashsthakare891@gmail.com", response.data)
        self.assertNotIn(b"<form", response.data)

    def test_unknown_route_returns_custom_not_found_page(self):
        response = self.client.get("/does-not-exist")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"PAGE NOT FOUND", response.data)


if __name__ == "__main__":
    unittest.main()
