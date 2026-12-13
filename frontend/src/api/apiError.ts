import axios from "axios";


export function getApiErrorMessage(
  error: unknown
): string {

  if (!axios.isAxiosError(error)) {

    if (error instanceof Error) {

      return error.message;
    }

    return "An unexpected error occurred.";
  }


  if (!error.response) {

    return (

      "Unable to communicate with the server. " +
      "Please check your connection."

    );
  }


  const status = error.response.status;


  switch (status) {

    case 400:

      return "Invalid request.";


    case 401:

      return (

        "Your authentication is no longer valid. " +
        "Please sign in again if required."

      );


    case 403:

      return (

        "You do not have permission to " +
        "perform this operation."

      );


    case 404:

      return "The requested resource was not found.";


    case 409:

      return (

        "The record has changed or the request " +
        "conflicts with an existing operation."

      );


    case 422:

      return "Please check the submitted information.";


    case 429:

      return (

        "Too many requests. " +
        "Please try again later."

      );


    case 503:

      return "The service is temporarily unavailable.";


    default:

      return (

        "The request could not be completed. " +
        "Please try again."

      );
  }
}