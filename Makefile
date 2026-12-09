NAME = libff.a
CC = cc
CFLAGS = -Wall -Wextra -Werror -I include -I libft
vpath %.c libft

SRCS = ft_isdigit.c ft_strlen.c ft_putstr_fd.c ft_strcmp.c ft_putnbr_fd.c ft_putchar_fd.c
OBJS = $(SRCS:.c=.o)

all: $(NAME)

$(NAME): $(OBJS)
	ar rcs $(NAME) $(OBJS)
%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@
clean:
	rm -f $(OBJS)
fclean: clean
	rm -f $(NAME) $(TESTE)
re: fclean all

.PHONY: all clean fclean re tests
