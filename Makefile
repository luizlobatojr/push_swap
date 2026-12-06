NAME = libff.a
CC = cc
CFLAGS = -Wall -Wextra -Werror
SRCS = ft_isdigit.c ft_strlen.c ft_putstr_fd.c ft_strcmp.c ft_putnbr_fd.c \
       

OBJS = $(SRCS:.c=.o)
TESTE = main

all: $(NAME)

$(NAME): $(OBJS)
	ar rcs $(NAME) $(OBJS)
test: $(NAME)
	$(CC) $(CFLAGS) main.c $(NAME) -o $(TESTE)
	./$(TESTE)
%.o: %.c push_swap.h
	$(CC) $(CFLAGS) -c $< -o $@
clean:
	rm -f $(OBJS)
fclean: clean
	rm -f $(NAME) $(TESTE)
re: fclean all

.PHONY: all clean fclean re test
