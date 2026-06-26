from deepface import DeepFace
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def get_face_embedding(image_path):
    """
    Generate embedding from image.

    Returns:
        (embedding, None)
        OR
        (None, error_message)
    """

    try:
        # Detect faces
        faces = DeepFace.extract_faces(
            img_path=image_path,
            detector_backend="opencv",
            enforce_detection=True
        )

        print("Faces Found:", len(faces))

        # No face found
        if len(faces) == 0:
            return None, "No face found"

        # Multiple faces found
        if len(faces) > 1:
            return None, "Multiple faces found"

        # Generate embedding
        embeddings = DeepFace.represent(
            img_path=image_path,
            detector_backend="opencv",
            model_name="Facenet512",
            enforce_detection=True
        )

        embedding = embeddings[0]["embedding"]

        print("Embedding Length:", len(embedding))

        return embedding, None

    except Exception as e:
        print("Face Error:", str(e))
        return None, str(e)


def compare_embeddings(
    stored_embedding,
    current_embedding,
    threshold=0.70
):
    """
    Compare two embeddings.

    Returns:
        (is_match, similarity)
    """

    stored_embedding = np.array(
        stored_embedding,
        dtype=np.float32
    ).reshape(1, -1)

    current_embedding = np.array(
        current_embedding,
        dtype=np.float32
    ).reshape(1, -1)

    similarity = cosine_similarity(
        stored_embedding,
        current_embedding
    )[0][0]

    print("Similarity:", similarity)

    is_match = similarity >= threshold

    return (
        is_match,
        float(similarity)
    )