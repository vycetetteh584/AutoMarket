import './App.css';
import Navbar from './components/Navbar';
import Footer from './components/Footer';

function App() {
    return (
        <div className="app">
            <Navbar />

            <main>
                <h2>Find your next vehicle</h2>
                <p>Browse vehicles from independent sellers.</p>
            </main>

            <Footer />
        </div>
    );
}

export default App;