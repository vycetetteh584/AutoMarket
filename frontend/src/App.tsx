import './App.css';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import CarCard from './components/CarCard';

interface Vehicle {
    id: number;
    make: string;
    model: string;
    year: number;
    price: number;
    mileage: number;
}

const vehicles: Vehicle[] = [
    {
        id: 1,
        make: "BMW",
        model: "M340i",
        year: 2020,
        price: 35000,
        mileage: 45000
    },
    {
        id: 2,
        make: "Audi",
        model: "S5",
        year: 2019,
        price: 30000,
        mileage: 55000
    },
    {
        id: 3,
        make: "Mercedes",
        model: "C300",
        year: 2021,
        price: 40000,
        mileage: 25000
    }
];

function App() {
    return (
        <div className="app">
            <Navbar />

            <main>
    <h2>Find your next vehicle</h2>
    <p>Browse vehicles from independent sellers.</p>

    <section id="vehicles" className="car-grid">
    {vehicles.map(vehicle => (
        <CarCard
            key={vehicle.id}
            make={vehicle.make}
            model={vehicle.model}
            year={vehicle.year}
            price={vehicle.price}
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