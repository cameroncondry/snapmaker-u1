import rim as prior

CENTER = prior.CENTER

CENTER_ORIGIN = (CENTER, CENTER, 0)


def box(x, y, height, z):
    return prior.box(x, y, height, (CENTER, CENTER, z))


def as_printed_side(part):
    diagonal = part.rotate(CENTER_ORIGIN, (CENTER, CENTER, 1), -45)
    tipped = diagonal.rotate(CENTER_ORIGIN, (CENTER, CENTER + 1, 0), -90)
    return tipped.translate((0, 0, -tipped.val().BoundingBox().zmin))
