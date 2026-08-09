    import { useState, useEffect } from "react";
import { authFetch } from "./api";

// Mirrors EnrollmentSerializer's fields exactly, including the nested
// course_detail from CourseListSerializer -- same "type the contract"
// pattern as Course in App.tsx.
interface Enrollment {
  id: number;
  course: number;
  course_detail: {
    id: number;
    title: string;
    description: string;
    price: string;
    duration_hours: number;
    instructor_name: string;
  };
  enrolled_at: string;
  is_active: boolean;
}

function MyCourses() {
  const [enrollments, setEnrollments] = useState<Enrollment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    authFetch("http://127.0.0.1:8000/api/enrollments/my/")
      .then((response) => {
        if (!response.ok) {
          throw new Error(`Server responded with ${response.status}`);
        }
        return response.json();
      })
      .then((data: Enrollment[]) => {
        setEnrollments(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  if (loading) return <p>Loading your courses...</p>;
  if (error) return <p>Something went wrong: {error}</p>;

  return (
    <div>
      <h2>My Courses</h2>
      {enrollments.length === 0 ? (
        <p>You haven't enrolled in any courses yet.</p>
      ) : (
        <ul>
          {enrollments.map((enrollment) => (
            <li key={enrollment.id}>
              <h3>{enrollment.course_detail.title}</h3>
              <p>
                Enrolled: {new Date(enrollment.enrolled_at).toLocaleDateString()}
              </p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default MyCourses;