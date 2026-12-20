# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    Makefile                                           :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/12/09 14:26:57 by lubatist          #+#    #+#              #
#    Updated: 2026/12/20 22:22:05 by lubatist         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

NAME = push_swap

CC = cc
CFLAGS = -Wall -Wextra -Werror
CPPFLAGS = -Iinclude

SRCS = src/main.c \
       src/stack/node_new.c \
       src/stack/stack_add_back.c \
       src/stack/stack_add_front.c \
       src/stack/stack_clear.c \
       src/stack/stack_init.c \
       src/stack/stack_is_sorted.c \
       src/indexing/index_stack.c \
       src/operations/pa.c \
       src/operations/pb.c \
       src/operations/push.c \
       src/operations/ra.c \
       src/operations/rb.c \
       src/operations/reverse_rotate.c \
       src/operations/rotate.c \
       src/operations/rra.c \
       src/operations/rrb.c \
       src/operations/rr.c \
       src/operations/rrr.c \
       src/operations/sa.c \
       src/operations/sb.c \
       src/operations/ss.c \
       src/operations/swap_top.c \
       src/parsing/check_duplicates.c \
       src/parsing/parse_args.c \
       src/parsing/parse_number.c \
       src/parsing/split_args.c \
       src/algorithms/radix/radix_sort.c \
       src/algorithms/medium/medium_utils.c \
       src/algorithms/medium/medium_sort.c \
       src/algorithms/simple/simple_sort.c \
       src/parsing/parse_options.c \
       src/disorder/compute_disorder.c \
       src/disorder/select_strategy.c \
       src/benchmark/bench_report.c 

OBJS = $(SRCS:.c=.o)

all: $(NAME)

$(NAME): $(OBJS)
	$(CC) $(CFLAGS) $(OBJS) -o $(NAME)

clean:
	rm -f $(OBJS)

fclean: clean
	rm -f $(NAME)

re: fclean all

.PHONY: all clean fclean re