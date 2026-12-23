import { Link } from 'react-router-dom'
import './Home.css'


function Home() {
    return (
        <main className="home-page">
            <nav className="home-navbar">
                <Link to="/" className="home-brand">
                    <i className="bi bi-brain-fill"></i>
                    <span>MindEase</span>
                </Link>

                <div className="home-nav-links">
                    <Link to="/login" className="home-login-link">
                        Sign In
                    </Link>

                    <Link to="/register" className="home-nav-button">
                        Get Started
                        <i className="bi bi-arrow-up-right"></i>
                    </Link>
                </div>
            </nav>

            <section className="home-hero">
                <div className="home-hero-overlay">
                </div>
                <div className="home-hero-content">
                    <span className="home-eyebrow">
                        <i className="bi bi-stars"></i>
                        YOUR SPACE FOR MENTAL WELLNESS
                    </span>

                    <h1>You deserve<br/> to feel <span>good within.</span></h1>
                    <p>
                        Life doesn't always have to be figured out.
                        Take a breath, give yourself some kindness & let MindEase support you as you find your way towards a healthier mind.
                    </p>

                    <div className="home-hero-actions">
                        <Link to="/register" className="home-primary-button">
                            Begin your journey
                            <i className="bi bi-arrow-right"></i>
                        </Link>

                        <Link to="/login" className="home-secondary-button">
                            Welcome back
                        </Link>
                    </div>

                    <div className="home-reassurance">
                        <i className="bi bi-heart-fill"></i>
                        A gentle reminder: taking care of yourself matters.
                    </div>
                </div>
                
                <div className="home-floating-card home-floating-card-one">
                    <div className="home-floating-icon sage-icon">
                        <i className="bi bi-wind"></i>
                    </div>
                    <div>
                        <strong>Breathe. You're here.</strong>
                        <span>
                            That's enough for now.<br/>
                            Take a deep breath, let go of the pressure & allow yourself to simply be.
                        </span>
                    </div>
                </div>

                <div className="home-floating-card home-floating-card-two">
                    <div className="home-floating-icon peach-icon">
                        <i className="bi bi-sun-fill"></i>
                    </div>
                    <div>
                        <strong>Be gentle with yourself.</strong>
                        <span>
                            You deserve that kindness.<br/>
                            Give yourself the same patience, love & understanding you freely offer others.
                        </span>
                    </div>
                </div>

                <div className="home-floating-card home-floating-card-three">
                    <div className="home-floating-icon lavender-icon">
                        <i className="bi bi-cloud-sun"></i>
                    </div>
                    <div>
                        <strong>Rest is productive.</strong>
                        <span>
                            It's okay to slow down.<br/>
                            Give yourself time to pause, recharge & breathe
                        </span>
                    </div>
                </div>

                <div className="home-floating-card home-floating-card-four">
                    <div className="home-floating-icon blue-icon">
                        <i className="bi bi-droplet-half"></i>
                    </div>
                    <div>
                        <strong>One moment at a time.</strong>
                        <span>
                            You don't need all the answers.<br/>
                            There's no need to rush or have everything figured out today.
                        </span>
                    </div>
                </div>

                <div className="home-floating-card home-floating-card-five">
                    <div className="home-floating-icon yellow-icon">
                        <i className="bi bi-sparkles"></i>
                    </div>
                    <div>
                        <strong>You are growing.</strong>
                        <span>
                            Even when it doesn't feel like it.<br/>
                            Every little step forward matters, even when progress feels hard to see.
                        </span>
                    </div>
                </div>

                <div className="home-floating-card home-floating-card-six">
                    <div className="home-floating-icon mint-icon">
                        <i className="bi bi-shield-check"></i>
                    </div>
                    <div>
                        <strong>This is your safe space.</strong>
                        <span>
                            You deserve to be heard.<br/>
                            Your thoughts matter, your feelings are valid & you deserve to be heard.
                        </span>
                    </div>
                </div>

                <div className="home-hero-bottom">
                    <span>YOUR MIND MATTERS</span>
                    <i className="bi bi-arrow-down"></i>
                    <span>SCROLL TO EXPLORE</span>
                </div>
            </section>

            <section className="home-intro">
                <div className="home-intro-heading">
                    <span className="home-section-eyebrow">
                        A SPACE THAT UNDERSTANDS
                    </span>

                    <h2>You don't have to carry<br/> everything <span>alone.</span></h2>
                    <p>
                        Your mental well-being deserves attention, patience & care. 
                        MindEase brings together supportive tools & resources to help you understand yourself & take meaningful steps towards feeling better.
                    </p>
                </div>

                <div className="home-feature-grid">
                    <article className="home-feature-card">
                        <div className="home-feature-icon">
                            <i className="bi bi-emoji-smile"></i>
                        </div>

                        <h3>Understand your feelings</h3>
                        <p>Check in with your emotions, track your moods & discover patterns in your well-being.</p>
                        <span>YOUR EMOTIONS MATTER</span>
                    </article>

                    <article className="home-feature-card">
                        <div className="home-feature-icon">
                            <i className="bi bi-journal-text"></i>
                        </div>

                        <h3>A place to let it out</h3>
                        <p>Give your thoughts room to breathe through private journaling & personal reflection.</p>
                        <span>YOUR STORY IS IMPORTANT</span>
                    </article>

                    <article className="home-feature-card">
                        <div className="home-feature-icon">
                            <i className="bi bi-people"></i>
                        </div>

                        <h3>Find your support</h3>
                        <p>Explore supportive communities & discover opportunities to connect with therapists.</p>
                        <span>YOU ARE NOT ALONE</span>
                    </article>

                    <article className="home-feature-card">
                        <div className="home-feature-icon">
                            <i className="bi bi-chat-heart"></i>
                        </div>

                        <h3>Someone to talk to</h3>
                        <p>Access a compassionate AI wellness companion whenever you need a little support.</p>
                        <span>IT'S OKAY TO REACH OUT</span>
                    </article>
                </div>
            </section>

            <section className="home-encouragement">
                <div className="home-encouragement-content">
                    <span>BE KIND TO YOURSELF</span>
                    <h2>Healing isn't a race.<br/> <em>Give yourself time.</em></h2>
                    <p>
                        Some days will be easier than others. That's okay.
                        You deserve care on the difficult days too.
                    </p>

                    <Link to="/register">
                        Take your first step
                        <i className="bi bi-arrow-right"></i>
                    </Link>
                </div>
            </section>

            <footer className="home-footer">
                <Link to="/" className="home-brand">
                    <i className="bi bi-brain-fill"></i>
                    <span>MindEase</span>
                </Link>
                <p>A little more kindness. A little more understanding. A healthier you.</p>
                <span>
                    © {new Date().getFullYear()} MindEase. Your mind matters.
                </span>
            </footer>
        </main>
    )
}

export default Home
