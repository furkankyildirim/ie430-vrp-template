"""Distance and duration matrices for an instance (Section 7.1).

Euclidean map: dist[i][j] = time[i][j] = sqrt((x_i - x_j)^2 + (y_i - y_j)^2), unrounded.
Geographic map: the Table API of the default OSRM service (driving profile), in blocks with
sources= and destinations= when there are more than about 100 locations, cached on disk, with
pauses between requests and retries with back-off. Coordinates in the URL are longitude,latitude.
Locations with identical coordinates share one row.

The matrices cover all depots and all customers and are saved to matrices/ (record the build
date in matrices/README.md).
"""


def main() -> None:
    raise NotImplementedError("TODO: write the matrix builder")


if __name__ == "__main__":
    main()
