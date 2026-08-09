import { useState, useEffect } from "react";
import Login from "./Login";
import Register from "./Register";
import MyCourses from "./MyCourses";
import "./App.css";

interface Course {
  id: number;
  title: string;
  slug: string;
  description: string;
  price: string;
  duration_hours: number;
  instructor_name: string;
}

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [showRegister, setShowRegister] = useState(false);
  const [courses, setCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Runs once on first load: check if a token already exists from a
  // previous session (e.g. the user refreshed the page). This is what
  // makes "staying logged in" survive a refresh.
  useEffect(() => {
    setIsLoggedIn(!!localStorage.getItem("access"));
  }, []);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/api/courses/")
      .then((response) => {
        if (!response.ok) throw new Error(`Server responded with ${response.status}`);
        return response.json();
      })
      .then((data: Course[]) => {
        setCourses(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  const handleLogout = () => {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    localStorage.removeItem("user");
    setIsLoggedIn(false);
  };

  // The gate: nothing below this renders until isLoggedIn is true.
  // showRegister decides WHICH unauthenticated screen to show --
  // this is the same "state controls which JSX renders" idea as
  // isLoggedIn itself, just one level deeper.
  if (!isLoggedIn) {
    if (showRegister) {
      return (
        <Register
          onRegisterSuccess={() => setIsLoggedIn(true)}
          onSwitchToLogin={() => setShowRegister(false)}
        />
      );
    }
    return (
      <div>
        <Login onLoginSuccess={() => setIsLoggedIn(true)} />
        <p>
          Don't have an account?{" "}
          <button type="button" onClick={() => setShowRegister(true)}>
            Sign Up
          </button>
        </p>
      </div>
    );
  }

  if (loading) return <p>Loading courses...</p>;
  if (error) return <p>Something went wrong: {error}</p>;

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between" }}>
        <h1>Course Catalog</h1>
        <button onClick={handleLogout}>Log Out</button>
      </div>
      {courses.length === 0 ? (
        <p>No courses available yet.</p>
      ) : (
        <ul>
          {courses.map((course) => (
            <li key={course.id}>
              <h2>{course.title}</h2>
              <p>{course.description}</p>
              <p>
                {course.duration_hours} hours &middot; Instructor:{" "}
                {course.instructor_name} &middot; ₹{course.price}
              </p>
            </li>
          ))}
        </ul>
      )}

      <hr />
      <MyCourses />
    </div>
  );
}

export default App;