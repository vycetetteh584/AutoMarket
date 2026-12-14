from rest_framework.test import APITestCase
from .models import Car
from django.contrib.auth.models import User

# Create your tests here.
class CarAPITests(APITestCase):
    def setUp(self):
        
        self.owner = User.objects.create_user(
            username="owner",
            password="test123"
        )

        self.other_user = User.objects.create_user(
            username="other_user",
            password="test123"
        )

        self.car = Car.objects.create(
            make="BMW",
            model="M340i",
            year=2020,
            price=35000,
            mileage=45000,
            seller=self.owner
        )

        self.car2 = Car.objects.create(
            make="Audi",
            model="S5",
            year=2019,
            price=30000,
            mileage=55000,
            seller=self.owner
        )

        self.car3 = Car.objects.create(
            make="Mercedes",
            model="C300",
            year=2021,
            price=40000,
            mileage=25000,
            seller=self.other_user
        )
    def test_get_cars(self):
        response = self.client.get("/api/cars/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["results"]), 3)
        self.assertEqual(response.data["count"], 3)
    
    def test_mileage_rollback(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.patch(
            f"/api/cars/{self.car.id}/",
            {"mileage": 30000}
        )

        self.assertEqual(response.status_code, 400)

        self.car.refresh_from_db()
        self.assertEqual(self.car.mileage, 45000)
    
    def test_mileage_increase(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.patch(
            f"/api/cars/{self.car.id}/",
            {"mileage": 60000}
        )

        self.assertEqual(response.status_code, 200)

        self.car.refresh_from_db()
        self.assertEqual(self.car.mileage, 60000)
    
    def test_non_owner_update(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.patch(
            f"/api/cars/{self.car.id}/",
            {"mileage": 80000}
        )

        self.assertEqual(response.status_code, 403)

        self.car.refresh_from_db()
        self.assertEqual(self.car.mileage, 45000)
        self.assertEqual(self.car.price, 35000)

    def test_unauthenticated_update(self):
        response = self.client.patch(
            f"/api/cars/{self.car.id}/",
            {"mileage": 70000}
        )

        self.assertIn(response.status_code, [401, 403])

        self.car.refresh_from_db()
        self.assertEqual(self.car.mileage, 45000)

    def test_price_only_update(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.patch(
            f"/api/cars/{self.car.id}/",
            {"price": 40000}
        )

        self.assertEqual(response.status_code, 200)

        self.car.refresh_from_db()
        self.assertEqual(self.car.price, 40000)
        self.assertEqual(self.car.mileage, 45000)

    def test_search_by_make(self):
        response = self.client.get("/api/cars/?search=bmw")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["make"], "BMW")

    def test_search_by_model(self):
        response = self.client.get("/api/cars/?search=s5")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["model"], "S5")
    
    def test_min_price_filter(self):
        response = self.client.get("/api/cars/?min_price=35000")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 2)

        for car in response.data["results"]:
            self.assertGreaterEqual(float(car["price"]), 35000)

    def test_max_price_filter(self):
        response = self.client.get("/api/cars/?max_price=35000")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 2)

        for car in response.data["results"]:
            self.assertLessEqual(float(car["price"]), 35000)
    
    def test_combined_price_filter(self):
        response = self.client.get(
            "/api/cars/?min_price=32000&max_price=38000"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["make"], "BMW")

    def test_price_ordering_ascending(self):
        response = self.client.get("/api/cars/?ordering=price")

        self.assertEqual(response.status_code, 200)

        prices = [
            float(car["price"])
            for car in response.data["results"]
        ]

        self.assertEqual(len(prices), 3)
        self.assertEqual(prices, sorted(prices))

    def test_price_ordering_descending(self):
        response = self.client.get("/api/cars/?ordering=-price")

        self.assertEqual(response.status_code, 200)

        prices = [
            float(car["price"])
            for car in response.data["results"]
        ]

        self.assertEqual(len(prices), 3)
        self.assertEqual(prices, sorted(prices, reverse=True))  

    def test_pagination(self):
        for i in range(4):
            Car.objects.create(
                make="Toyota",
                model=f"Camry {i}",
                year=2022,
                price=25000,
                mileage=20000,
                seller=self.owner
            )
        response = self.client.get("/api/cars/?page=1")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 7)
        self.assertEqual(len(response.data["results"]), 5)
        self.assertIsNotNone(response.data["next"])
        self.assertIsNone(response.data["previous"])

        page1_ids = {
            car["id"] for car in response.data["results"]
                }

        response = self.client.get("/api/cars/?page=2")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 7)
        self.assertEqual(len(response.data["results"]), 2)
        self.assertIsNone(response.data["next"])
        self.assertIsNotNone(response.data["previous"])
        
        page2_ids = {
            car["id"] for car in response.data["results"]
        }

        self.assertTrue(page1_ids.isdisjoint(page2_ids))
        all_ids = page1_ids | page2_ids
        self.assertEqual(len(all_ids), 7)

        expected_ids = set(
            Car.objects.values_list("id", flat=True)
        )

        self.assertEqual(all_ids, expected_ids)
    
    def test_search_no_results(self):
        response = self.client.get("/api/cars/?search=Ferrari")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)
        self.assertEqual(response.data["results"], [])

    def test_invalid_ordering(self):
        response = self.client.get(
            "/api/cars/?ordering=color"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 3)
        self.assertEqual(len(response.data["results"]), 3)

        default_response = self.client.get("/api/cars/")

        self.assertEqual(
            response.data["results"],
            default_response.data["results"]
        )

    def test_invalid_page(self):
        response = self.client.get("/api/cars/?page=999")

        self.assertEqual(response.status_code, 404)

    def test_conflicting_price_filters(self):
        response = self.client.get(
            "/api/cars/?min_price=40000&max_price=20000"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)
        self.assertEqual(response.data["results"], [])