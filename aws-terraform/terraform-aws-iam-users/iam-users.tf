# Create IAM users using a dynamic loop
resource "aws_iam_user" "this" {
  for_each = toset(var.iam_users)

  name = each.key
  tags = var.tags
}

# Conditionally create IAM access keys only if requested
resource "aws_iam_access_key" "this" {
  for_each = var.create_access_keys ? toset(var.iam_users) : []

  user       = each.key
  depends_on = [aws_iam_user.this]  # Ensure users are created before keys
}