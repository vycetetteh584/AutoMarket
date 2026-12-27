import './App.css';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import CarCard from './components/CarCard';
import { useState, useEffect } from 'react';



interface Vehicle {
    id: number;
    make: string;
    model: string;
    year: number;
    price: string;
    mileage: number;
}

interface PaginatedResponse<T> {
    count: number;
    next: string | null;
    previous: string | null;
    results: T[];
}



function App() {

  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

useEffect(() => {
    const controller = new AbortController();

    async function fetchVehicles() {
        try {
            const response = await fetch(
                "http://localhost:8000/api/cars/",
                {
                    signal: controller.signal
                }
            );

            if (!response.ok) {
                throw new Error("Failed to fetch vehicles");
            }

            const data: PaginatedResponse<Vehicle> =
                await response.json();

            if (!controller.signal.aborted) {
                setVehicles(data.results);
            }

        } catch (error) {
            if (!controller.signal.aborted) {
                console.error(error);
                setError("Failed to load vehicles.");
            }

        } finally {
            if (!controller.signal.aborted) {
                setLoading(false);
            }
        }
    }

    fetchVehicles();

    return () => {
        controller.abort();
    };
}, []);

    return (
        <div className="app">
            <Navbar />

            <main>
    <h2>Find your next vehicle</h2>
    <p>Browse vehicles from independent sellers.</p>
    {loading && <p>Loading vehicles...</p>}

    {error && <p>{error}</p>}

    {!loading && !error && vehicles.length === 0 && (
    <p>No vehicles found.</p>
)}

    <section id="vehicles" className="car-grid">
    {vehicles.map(vehicle => (
        <CarCard
            key={vehicle.id}
            make={vehicle.make}
            model={vehicle.model}
            year={vehicle.year}
            price={Number(vehicle.price)}
            mileage={vehicle.mileage}
        />
    ))}
</section>
</main>

            <Footer />
        </div>
    );
}

export default App;