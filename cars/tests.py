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