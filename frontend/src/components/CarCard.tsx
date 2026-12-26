interface CarCardProps {
    make: string;
    model: string;
    year: number;
    price: number;
    mileage: number;
}

function CarCard({ make, model, year, price, mileage }: CarCardProps) {
    return (
        <article className="car-card">
            <div className="car-image">
                Vehicle Image
            </div>

            <div className="car-details">
                <h3>{year} {make} {model}</h3>
                <h4>${price.toLocaleString()}</h4>
                <p>{mileage.toLocaleString()} miles</p>
                <button>View Listing</button>
            </div>
        </article>
    );
}

export default CarCard;