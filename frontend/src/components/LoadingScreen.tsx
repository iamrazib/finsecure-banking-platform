import { Landmark, LoaderCircle } from "lucide-react";


export default function LoadingScreen() {

  return (

    <div className="loading-screen">

      <Landmark size={48} />

      <h1>FinSecure</h1>

      <LoaderCircle
        className="spinner"
        size={28}
        aria-hidden="true"
      />

      <p role="status">
        Establishing secure session...
      </p>

    </div>
  );
}